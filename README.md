# Dot 介紹網站＋試玩版（PWA）

純靜態網站，部署在 GitHub Pages：https://eliliao0515.github.io/dot-site/

- `index.html`：介紹網站（CSS 直接寫在頁面裡，首屏只需要一個請求）
- `play/`：試玩版 PWA（`manifest.webmanifest`、`sw.js` 離線快取）
- `play/questions.js`、`assets/glyphs.js`：由 `tools/build_data.py` 從 `../content/symbols.json` 產生（只讀，不改 App 的資料）
- `tools/make_assets.py`：產生 App 圖示、把 `../UIR/` 的畫面轉成 WebP
- `tools/make_qr.py`：產生 `assets/qr.svg`（需要 `pip install qrcode`）
- `tools/stamp_sw.py`：依檔案內容更新 service worker 版本，手機才會拿到新版

本機預覽：`python3 -m http.server 8765 -d website`，打開 http://localhost:8765/

部署：`sh website/tools/deploy.sh "說明"`（會自動跑 build_data 和 stamp_sw）

示範影片：`tools/make_video.py 原始錄影.mp4` 會剪輯並產生 `assets/demo.mp4`、`assets/demo-poster.jpg`（需要 ffmpeg、Pillow、qrcode）。剪輯點和字幕在檔案裡的 `CLIPS`。
