# 環境

所有東西都裝在專案內，不安裝任何東西到全域（使用者的硬性要求）。

## 基本環境

```bash
uv sync                 # Python 3.12，套件在 .venv/，快取在 .uv-cache/
```

- 模型權重（TTS、語音辨識、聲紋）放共用的 `~/.cache/huggingface`，程式預設離線讀取。新機器第一次用前加 `HF_HUB_OFFLINE=0` 跑一次下載。需要 Apple Silicon 與 Metal GPU。
- ffmpeg：用 `imageio-ffmpeg` 附帶的靜態檔（`.venv` 內），程式透過 `lib/paths.py: ffmpeg()` 取得。系統沒有 ffmpeg，也不需要裝。
- 字型：`assets/fonts/` 的 Noto Sans CJK TC（OFL）。Manim 在行程內用 `manimpango.register_font` 註冊，不放到 `~/.fonts`。

## 渲染環境

ManimCE 需要 pycairo，而 pycairo 在 macOS 沒有 wheel，要對 cairo 編譯。做法是**專案內的 micromamba**（使用者 2026-11-07 同意）：

```bash
./scripts/setup.sh      # 從零建立：tools/micromamba → .sysdeps/（cairo、pango、pkg-config、zlib、expat）→ uv sync
```

- 全部在專案資料夾內：`tools/`、`.mamba/`、`.sysdeps/`、`.venv/`、`.uv-cache/`（都在 `.gitignore`）。刪掉就乾淨。
- pycairo 編譯時寫入指向 `.sysdeps/lib` 的 rpath，平常執行不需要環境變數；但如果 repo 搬過位置、或是在新的 git worktree 內共用主 repo 的 `.sysdeps/lib` 而出現 `Library not loaded: .../libcairo.2.dylib` 錯誤，執行 manim 時請加上：
  ```bash
  DYLD_FALLBACK_LIBRARY_PATH="$PWD/.sysdeps/lib" uv run python -m manim ...
  ```
  （worktree 內先照下節建立 `.sysdeps` 軟連結，或直接指向主 clone 的 `.sysdeps/lib`。）
- manim 已列在預設依賴群組（`default-groups = ["render", "dev"]`；`dev` 群組是 pytest，`uv run pytest` 跑 `lib/test_*.py`），平常 `uv sync`、`uv run` 就有 manim。
  如果 uv 快取被清掉、要重新編譯 pycairo，請跑 `scripts/setup.sh`，不要直接 `uv sync`（缺少編譯環境變數會失敗）。
- **Blender（選用）**：repo 不安裝也不依賴它，要裝先問使用者。用途與做法見 `.agents/skills/animate/references/3d.md`。
- 沒有 LaTeX：公式用 `kit.M()`、`fraction()` 排。需要 MathTex 時再評估（例如 Manim 內建的 Typst）。

## Worktree

任務在 `.worktrees/<task-slug>` 裡做，主 clone 不開發、不 pull、不切分支。通常 Root Main Agent 已經備好環境；開工前確認，缺的自己補：

```bash
M=<主 clone 的絕對路徑>
git submodule update --init --remote concept-wiki   # 接續做到一半的影片時，改 checkout 它 state.json 的 wiki_commit
ln -s "$M/.venv" .venv                              # 共用 venv；之後的 uv 指令都帶 UV_NO_SYNC=1，避免改到主 clone
ln -s "$M/.env" .env; ln -s "$M/secrets" secrets; ln -s "$M/.sysdeps" .sysdeps; ln -s "$M/assets/music" assets/music
ln -s "$M/assets/voice" assets/voice              # 旁白的參考錄音，合成 TTS 才需要
ln -s "$M"/assets/sfx/*.wav assets/sfx/          # 逐檔連結；assets/sfx/ 已存在，連整個資料夾會變成 assets/sfx/sfx
```

- 共用 venv 時，指令寫成 `UV_NO_SYNC=1 uv run python …`，測試用 `UV_NO_SYNC=1 uv run python -m pytest`。要新增或升級套件就不要連 `.venv`，改連 `.sysdeps` 後在 worktree 跑 `scripts/setup.sh`。
- 只做文件或程式任務時，連 `.venv` 就夠。
- 資料夾的軟連結會被 git 列成未追蹤檔（`.gitignore` 的規則只比對真的資料夾）：**不要 `git add`**，開 PR 前用 `rm -f <連結>` 拿掉（結尾不加斜線）。
- worktree 由 Root Main Agent 在 PR 合併後移除，Repo Agent 不刪。

## 硬碟與中繼檔（鐵律，使用者 2026-12-28）

1. **Blender 逐幀 PNG**：每場 `.mp4` 壓完並驗證格數後，立即自動刪除該場的 `_*_frames/`。由 `lib/cleanup.py` 的 `drop_frames()` 執行（`animate` 的 `references/3d.md` 第 5 節）。
2. **完片歸位主 clone 時只留**：`deliver/` 的最終 `.mp4`、`short/short-yt.mp4`、`short/short-social.mp4`（第 2 支在 `short-2/`）、字幕與 metadata。`media/`、`board/`、`mix.wav`、舊預覽、旁白音檔等一律不留。

```bash
uv run python lib/cleanup.py <id>        # 預演：列出留什麼、刪什麼
uv run python lib/cleanup.py <id> --go   # 真的刪
```

- **時機**：影片定版、已排程、PR 合併之後，由 Root Main Agent 在移動 `out/<id>` 之前執行。Repo Agent 只跑預演，把結果寫進 PR。
- **刪了就沒有快取**：旁白音檔也會刪，之後要改成片就得重新合成（TTS 每次結果不同）。還可能再改就先不要跑 `--go`。
