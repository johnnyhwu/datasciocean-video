"""analytics.py 影片對照表與「相關影片」漏綁警告的單元測試（不連線）：uv run python lib/test_analytics.py"""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from datetime import date, datetime, timedelta
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analytics  # noqa: E402

LONG, SHORT, SHORT2, OLD = "LONGLONG_01", "SHORT-SHO_1", "SHORT-SHO_2", "OLDOLDOLD_1"


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / "state").mkdir()
        self.write("v001-a/state.json", {"status": "已發布", "published_at": "2026-01-01T09:00+08:00"})
        self.write("v001-a/upload-result.json", {"video_id": LONG})
        for p in (mock.patch.object(analytics, "ROOT", self.root),
                  mock.patch.object(analytics, "video_dir", lambda vid: self.root / "videos" / vid)):
            p.start()
            self.addCleanup(p.stop)

    def write(self, rel, data):
        p = self.root / "videos" / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(data))


class OursTest(Base):
    def test_no_short(self):
        self.assertEqual(analytics.ours_by_id(), {LONG: "v001-a"})

    def test_short_from_upload_result(self):
        self.write("v001-a/short/upload-result.json", {"video_id": SHORT})
        self.assertEqual(analytics.ours_by_id(), {LONG: "v001-a", SHORT: "v001-a (short)"})

    def test_short_from_handoff_url(self):
        for url in (f"https://youtube.com/shorts/{SHORT}", f"https://www.youtube.com/shorts/{SHORT}?feature=share",
                    f"https://youtu.be/{SHORT}", f"https://www.youtube.com/watch?v={SHORT}"):
            with self.subTest(url):
                self.write("v001-a/short/handoff.json", {"video_id": "v001-a", "yt_short_url": url})
                self.assertEqual(analytics.ours_by_id(), {LONG: "v001-a", SHORT: "v001-a (short)"})

    def test_two_shorts(self):
        """一長片拆 2 支：short/ 與 short-2/ 各自標名稱，不互相蓋掉。"""
        self.write("v001-a/short/upload-result.json", {"video_id": SHORT})
        self.write("v001-a/short-2/upload-result.json", {"video_id": SHORT2})
        self.assertEqual(analytics.ours_by_id(), {LONG: "v001-a", SHORT: "v001-a (short)", SHORT2: "v001-a (short-2)"})

    def test_short_not_uploaded_yet(self):
        for hand in ({"video_id": "v001-a"}, {"video_id": "v001-a", "yt_short_url": None}, {"video_id": "v001-a", "yt_short_url": ""}):
            with self.subTest(hand):
                self.write("v001-a/short/handoff.json", hand)
                self.assertEqual(analytics.ours_by_id(), {LONG: "v001-a"})

    def test_overview_labels(self):
        """overview() 整條路：長片、Short、舊影片各自標對；Short 不混進長片累計。"""
        self.write("v001-a/short/upload-result.json", {"video_id": SHORT})

        def query(**kw):
            rows = [[i, 10, 5, 50.0, 0] for i in (OLD, SHORT, LONG)] if kw.get("dimensions") == "video" else []
            return mock.Mock(execute=lambda: {"columnHeaders": [], "rows": rows})

        ya = mock.Mock()
        ya.reports.return_value.query.side_effect = query
        with mock.patch.object(analytics, "service", return_value=ya), \
                mock.patch.object(analytics, "reach", return_value={"reports": 0, "videos": {}}):
            o = analytics.overview()
        self.assertEqual({v["video_id"]: v["ours"] for v in o["top_videos"]},
                         {OLD: None, SHORT: "v001-a (short)", LONG: "v001-a"})
        self.assertEqual([m["video"] for m in o["ours_lifetime"]], ["v001-a"])

    def test_due_ignores_short(self):
        self.write("v001-a/short/upload-result.json", {"video_id": SHORT})
        self.assertEqual({r[0] for r in analytics.due(date(2026, 3, 1))}, {"v001-a"})


class PublishDayTest(Base):
    """YouTube 以太平洋時間分日：查詢的起日要是公開當下的太平洋日期，不是台北日期。"""

    def publish(self, at):
        self.write("v001-a/state.json", {"status": "已發布", "published_at": at})

    def queries(self, fn):
        """跑 fn，回傳它對這支長片發出的所有 (startDate, endDate)。"""
        seen = []

        def query(**kw):
            if "filters" in kw:
                seen.append((kw["startDate"], kw["endDate"]))
            return mock.Mock(execute=lambda: {"columnHeaders": [], "rows": []})

        ya = mock.Mock()
        ya.reports.return_value.query.side_effect = query
        with mock.patch.object(analytics, "service", return_value=ya), \
                mock.patch.object(analytics, "reach", return_value={"reports": 0, "videos": {}}), \
                contextlib.redirect_stdout(io.StringIO()):
            return fn(), seen

    def test_yt_day_boundaries(self):
        for at, want in (("2026-12-29T09:00+08:00", date(2026, 12, 28)),     # v012：太平洋 12-28 17:00
                         ("2026-12-29T15:59+08:00", date(2026, 12, 28)),     # 冬令換日是台北 16:00
                         ("2026-12-29T16:00+08:00", date(2026, 12, 29)),
                         ("2026-07-10T14:59+08:00", date(2026, 7, 9)),       # 夏令換日是台北 15:00
                         ("2026-07-10T15:00+08:00", date(2026, 7, 10)),
                         ("2027-01-01T09:00+08:00", date(2026, 12, 31)),     # v013：跨年
                         ("2027-01-01T01:00+00:00", date(2026, 12, 31))):    # 同一刻用 UTC 寫也一樣
            with self.subTest(at):
                self.assertEqual(analytics.yt_day(datetime.fromisoformat(at)), want)

    def test_fetch_includes_publish_day(self):
        self.publish("2026-12-29T09:00+08:00")
        for w, end in (("d7", "2027-01-04"), ("d28", "2027-01-25")):
            with self.subTest(w):
                o, seen = self.queries(lambda: analytics.fetch("v001-a", w))
                self.assertEqual((o["from"], o["to"]), ("2026-12-28", end))
                self.assertEqual(set(seen), {("2026-12-28", end)})           # 總計、留存、來源、每日都用同一段

    def test_overview_lifetime_includes_publish_day(self):
        self.publish("2026-12-29T09:00+08:00")
        o, seen = self.queries(analytics.overview)
        m = o["ours_lifetime"][0]
        self.assertEqual((m["published"], m["from"]), ("2026-12-29", "2026-12-28"))
        self.assertEqual(len(seen), 2)                                       # 累計和流量來源兩次查詢都要對
        self.assertEqual({s for s, _ in seen}, {"2026-12-28"})

    def test_overview_just_published_has_valid_range(self):
        self.publish(datetime.now().astimezone().isoformat())
        _, seen = self.queries(analytics.overview)
        self.assertTrue(seen and all(s <= e for s, e in seen))

    def test_due_date(self):
        """迄日在太平洋過完、再加 3 天延遲才到期；台北 09:00 公開的影片是第 N+3 天。"""
        self.publish("2026-12-29T09:00+08:00")
        status = lambda d: dict(r[1:] for r in analytics.due(d))["d7"]
        self.assertEqual(status(date(2027, 1, 7)), "2027-01-08 到期")
        self.assertEqual(status(date(2027, 1, 8)), "到期")


class RelatedVideoTest(Base):
    """Short 2026-01-02 公開；數據涵蓋到 2026-01-07。"""
    TO, FETCHED = "2026-01-07", "2026-01-11T10:00+08:00"

    def setUp(self):
        super().setUp()
        self.short()

    def short(self, name="short", yt=SHORT, **kw):
        # privacy 停在 private 是真實情況：排程公開後檔案不會自己更新
        self.write(f"v001-a/{name}/upload-result.json",
                   {"video_id": yt, "privacy": "private", "scheduled_at": "2026-01-02T09:00+08:00", **kw})

    def warn(self, sources, to=TO, fetched=FETCHED, **kw):
        return analytics.related_video_warnings({"v001-a": sources}, to, fetched, **kw)

    def test_zero_or_missing_link_traffic_warns(self):
        for src in ({}, {"SUBSCRIBER": 20}, {"SHORTS_CONTENT_LINKS": 0}):
            with self.subTest(src):
                w = self.warn(src, short_views={SHORT: 191})
                self.assertEqual(len(w), 1)
                for part in ("v001-a (short)", "191", "相關影片", f"studio.youtube.com/video/{SHORT}/edit"):
                    self.assertIn(part, w[0])

    def test_link_traffic_no_warning(self):
        self.assertEqual(self.warn({"SHORTS_CONTENT_LINKS": 7}), [])

    def test_not_published_no_warning(self):
        self.short(scheduled_at=None)                                        # 只上傳成私人
        self.assertEqual(self.warn({}), [])
        (self.root / "videos/v001-a/short/upload-result.json").unlink()      # 沒上傳過
        self.assertEqual(self.warn({}), [])

    def test_public_without_schedule_warns(self):
        self.short(scheduled_at=None, privacy="public", uploaded_at="2026-01-02T09:00+08:00")
        self.assertEqual(len(self.warn({})), 1)

    def test_data_not_covering_short_no_warning(self):
        self.assertEqual(self.warn({}, to="2026-01-01"), [])                 # 視窗在 Short 公開前就結束
        self.assertEqual(self.warn({}, fetched="2026-01-04T10:00+08:00"), [])  # 抓太早，數據還沒到 Short 公開那天

    def test_two_shorts_each_warned(self):
        self.short("short-2", SHORT2, scheduled_at="2026-01-04T09:00+08:00")
        self.assertEqual([("(short)" in w, "(short-2)" in w) for w in self.warn({})], [(True, False), (False, True)])

    def printed(self, fn, o):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            fn(o)
        return buf.getvalue()

    def test_show_d7_prints_warning_even_without_data(self):
        o = {"video": "v001-a", "window": "d7", "from": "2026-01-01", "to": self.TO, "fetched_at": self.FETCHED,
             "totals": {}, "traffic_sources": []}
        self.assertIn("⚠️", self.printed(analytics.show, o))
        o["traffic_sources"] = [{"source": "SHORTS_CONTENT_LINKS", "views": 7, "minutes": 13}]
        self.assertNotIn("⚠️", self.printed(analytics.show, o))

    def test_show_overview_prints_warning(self):
        mine = {"video": "v001-a", "title": "", "days": 7, "traffic_sources": {"SUBSCRIBER": 3}}
        o = {"from": "2025-12-11", "to": self.TO, "fetched_at": self.FETCHED, "channel": {}, "traffic_sources": [],
             "top_videos": [{"video_id": SHORT, "views": 191, "subs": 0, "avg_pct": 48.7, "ours": "v001-a (short)"}],
             "ours_lifetime": [mine]}
        out = self.printed(analytics.show_overview, o)
        self.assertIn("⚠️", out)
        self.assertIn("觀看 191 次", out)
        del mine["traffic_sources"]                                          # 舊格式沒有這欄：不知道，不當成 0
        self.assertNotIn("⚠️", self.printed(analytics.show_overview, o))


class ReachTest(unittest.TestCase):
    HEAD = "date,channel_id,video_id,video_thumbnail_impressions,video_thumbnail_impressions_ctr\n"

    def test_reissued_report_replaces_instead_of_adding(self):
        old, new = self.HEAD + "20261201,c,A,100,0.01\n20261201,c,B,5,0\n", self.HEAD + "20261201,c,A,110,0.02\n"
        for files in ([("t1", old), ("t2", new)], [("t2", new), ("t1", old)]):     # 和讀檔順序無關
            rows = analytics.merge_reports(files)
            self.assertEqual(rows[("20261201", "A")], (110.0, 0.02))
            self.assertEqual(rows[("20261201", "B")], (5.0, 0.0))

    def test_window_is_inclusive(self):
        rows = {("20261201", "A"): (100, .01), ("20261202", "A"): (100, .03), ("20261203", "A"): (999, 1)}
        got = analytics.reach_window(rows, date(2026, 12, 1), date(2026, 12, 2))["A"]
        self.assertEqual(got, {"impressions": 200, "clicks": 4, "ctr": .02, "days": 2})

    def test_pooled_ctr_gate(self):
        pool = analytics.pooled_ctr([{"impressions": 1900, "clicks": 19}, {"impressions": 99, "clicks": 0}])
        self.assertFalse(pool["enough"])
        self.assertIn("樣本不足", analytics.fmt_ctr(pool))
        pool = analytics.pooled_ctr([{"impressions": 1900, "clicks": 60}, {"impressions": 100, "clicks": 0}])
        self.assertEqual((pool["enough"], pool["ctr"]), (True, .03))      # 總點擊 ÷ 總曝光，不是各片平均
        self.assertIn("可以判讀", analytics.fmt_ctr(pool))
        self.assertIn("樣本不足", analytics.fmt_ctr(analytics.pooled_ctr([])))

    def test_wilson(self):
        lo, hi = analytics.wilson(0, 100)
        self.assertEqual(lo, 0)
        self.assertAlmostEqual(hi, .037, places=3)
        self.assertIsNone(analytics.wilson(0, 0))


class TriageTest(Base):
    def published(self, hours):
        self.write("v001-a/state.json", {"status": "已發布", "published_at": (datetime.now().astimezone() - timedelta(hours=hours)).isoformat()})

    def test_window(self):
        for hours, want in ((35, None), (37, False), (71, False), (73, True), (119, True), (121, None)):
            with self.subTest(hours):
                self.published(hours)
                got = analytics.triage_due()
                self.assertEqual([x[2] for x in got], [] if want is None else [want])
        self.published(48)
        self.write("v001-a/triage48.json", {})
        self.assertEqual(analytics.triage_due(), [])          # 診斷過就不再列

    def test_verdicts(self):
        for args, want in (((None, None), "wait"),
                           ((99, 0), "low_exposure"),
                           ((100, 0), "unclear"),              # 100 次 0 點擊：區間上限 3.7%，還不能說低
                           ((400, 1), "repackage"),
                           ((400, 1, 500, .9), "repackage"),   # 兩種都有時先處理包裝
                           ((400, 20), "no_retention"),
                           ((400, 20, 150, .29), "ok"),
                           ((400, 20, 150, .30), "hook"),
                           ((400, 20, 99, .53), "hook_hint")):  # 觀看沒過閘門只當線索
            with self.subTest(args):
                self.assertEqual(analytics.diagnose(*args)["verdict"], want)
                self.assertIn(want, analytics.TRIAGE_ACTION)

    def run_triage(self, reach_days, curve):
        """公開 48 小時；reach_days：{公開後第幾個太平洋日: (曝光, 點閱率)}"""
        self.published(48)
        self.write("v001-a/timeline.json", {"duration": 100, "scenes": [
            {"id": "s", "start": 0, "duration": 100, "sentences": [{"id": "a", "start": 0, "display": "x"}]}]})
        start = analytics.releases()[0][1].astimezone(analytics.YT_DAY).date()
        rows = {((start + timedelta(days=d)).strftime("%Y%m%d"), LONG): v for d, v in reach_days.items()}
        ya = mock.Mock()
        ya.reports.return_value.query.side_effect = lambda **kw: mock.Mock(
            execute=lambda: {"rows": curve if kw.get("dimensions") else [[200]]})
        with mock.patch.object(analytics, "reach_rows", return_value=(1, rows)), mock.patch.object(analytics, "service", return_value=ya):
            return analytics.triage("v001-a"), (self.root / "videos/v001-a/triage48.json").exists()

    def test_waits_until_first_full_day(self):
        o, saved = self.run_triage({0: (500, 0)}, [])
        self.assertEqual((o["verdict"], saved), ("wait", False))       # 沒存檔，下次還會提醒

    def test_triage_end_to_end(self):
        o, saved = self.run_triage({0: (100, .05), 1: (300, .05)}, [[.01, 1.0], [.3, .5], [1.0, .2]])
        self.assertEqual((o["impressions"], o["clicks"], o["lost_first_30s"], o["verdict"], saved), (400, 20, .5, "hook", True))

    def test_repackage_prints_backup(self):
        self.write("v001-a/upload.json", {"backup_package": {"title": "備用標題", "thumbnail": "thumbs/B.png"}})
        o, _ = self.run_triage({0: (100, 0), 1: (300, 0)}, [])
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            analytics.show_triage(o)
        self.assertIn("備用標題", buf.getvalue())
        self.assertIn("同意後", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
