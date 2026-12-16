```text
 ██░ ██  ▄▄▄       ██▓    ▓█████  ██░ ██  ▒█████   █    ██  ███▄    █ ▓█████▄
▓██░ ██▒▒████▄    ▓██▒    ▓█   ▀ ▓██░ ██▒▒██▒  ██▒ ██  ▓██▒ ██ ▀█   █ ▒██▀ ██▌
▒██▀▀██░▒██  ▀█▄  ▒██░    ▒███   ▒██▀▀██░▒██░  ██▒▓██  ▒██░▓██  ▀█ ██▒░██   █▌
░▓█ ░██ ░██▄▄▄▄██ ▒██░    ▒▓█  ▄ ░▓█ ░██ ▒██   ██░▓▓█  ░██░▓██▒  ▐▌██▒░▓█▄   ▌
░▓█▒░██▓ ▓█   ▓██▒░██████▒░▒████▒░▓█▒░██▓░ ████▓▒░▒▒█████▓ ▒██░   ▓██░░▒████▓
 ▒ ░░▒░▒ ▒▒   ▓▒█░░ ▒░▓  ░░░ ▒░ ░ ▒ ░░▒░▒░ ▒░▒░▒░ ░▒▓▒ ▒ ▒ ░ ▒░   ▒ ▒  ▒▒▓  ▒
 ▒ ░▒░ ░  ▒   ▒▒ ░░ ░ ▒  ░ ░ ░  ░ ▒ ░▒░ ░  ░ ▒ ▒░ ░░▒░ ░ ░ ░ ░░   ░ ▒░ ░ ▒  ▒
 ░  ░░ ░  ░   ▒     ░ ░      ░    ░  ░░ ░░ ░ ░ ▒   ░░░ ░ ░    ░   ░ ░  ░ ░  ░
 ░  ░  ░      ░  ░    ░  ░   ░  ░ ░  ░  ░    ░ ░     ░              ░    ░
```

# HaleHound™ — Bioluminescent ASCII Jumping Spider

**By [JesseCHale](https://github.com/JesseCHale) | [HaleHound.com](https://halehound.com)**

Interactive 60 FPS bioluminescent micro-ASCII **Bold Jumping Spider (*Phidippus*)** with 3D arched fuzzy legs, iridescent emerald chelicerae, curious head-tilt cursor tracking, silk-tethered parabolic ballistic leaps, and triple-fang venom strikes — runs either as a **standalone 60 FPS full-screen browser screensaver** (`index.html`) or as a **zero-dependency Python 3 terminal screensaver** (`spider.py`).

![HaleHound™ ASCII Jumping Spider Preview](preview.gif)

Live demo: **https://jessechale.github.io/HaleHound-ASCII-Jumping-Spider/**

---

## Modes & Controls

- **Stalker** — *Phidippus* jumping spider snap-turns toward your cursor, skitters in crisp bursts, freezes with a curious head-tilt, waves its fuzzy pedipalps, and watches you with huge specular eyes and metallic emerald chelicerae.
- **Auto Hunt** — Autonomous prowling, skittering, and unprovoked silk-tethered ballistic leaps across the dark void.
- **Jump Strike** — Click anywhere (or press `Space` / `J`) to make her anchor a glowing safety-silk tether, crouch low, launch into a 3D parabolic ballistic jump (`1.56×` toward the camera mid-air), and slam into a triple-fang venom bite with crimson shockwave, screen-shake, and creeping venom veins.

---

## Option 1: Standalone Browser / Desktop Screensaver

1. Clone or download this repo and open `index.html` locally (single self-contained file, works offline), or open the live GitHub Pages URL above.
2. Move your cursor anywhere on screen to be tracked. Click anywhere (or press `Space`) to trigger a ballistic Jump Strike.
3. Press `F` (or click **FULLSCREEN**) for fullscreen mode.

### Use as a Lock-Screen Screensaver
- **macOS:** Install [WebViewScreenSaver](https://github.com/liquidx/webviewscreensaver), open **System Settings -> Screen Saver -> WebViewScreenSaver -> Options**, and point it to `https://jessechale.github.io/HaleHound-ASCII-Jumping-Spider/` or your local `file:///path/to/index.html`.
- **Windows:** Install [Lively Wallpaper](https://www.rocksdanister.com/lively/) or [WebPageScreensaver](https://github.com/cwc/web-page-screensaver) and add `index.html` or the GitHub Pages URL.

---

## Option 2: Terminal Screensaver (macOS / Linux / Windows)

Pure Python 3 with 24-bit ANSI truecolor. No `pip install` needed.

```bash
git clone https://github.com/JesseCHale/HaleHound-ASCII-Jumping-Spider.git
cd HaleHound-ASCII-Jumping-Spider
python3 spider.py
```

Or run directly without cloning:

```bash
# macOS / Linux
curl -sL https://raw.githubusercontent.com/JesseCHale/HaleHound-ASCII-Jumping-Spider/main/spider.py | python3
```

```powershell
# Windows (PowerShell / Windows Terminal)
irm https://raw.githubusercontent.com/JesseCHale/HaleHound-ASCII-Jumping-Spider/main/spider.py | python
```

### Terminal Keys & Flags
- `--fps 30` — target frame rate
- `--mode hunt|stalk` — starting mode (`hunt` enables autonomous jumps, `stalk` prowls until triggered)
- `Space` / `j` — launch silk-tethered ballistic Jump Strike
- `a` — toggle Auto-Hunt jumps
- `q` or `Ctrl+C` — exit cleanly

---

## License & Trademark

- **Source Code:** Released under the **[MIT License](LICENSE)** — Copyright (c) 2026 Jesse C. Hale.
- **Trademark Notice:** See **[TRADEMARK.md](TRADEMARK.md)** — **HaleHound™** and the HaleHound name, wordmark, ASCII branding, and [HaleHound.com](https://halehound.com) are trademarks of Jesse C. Hale. The MIT License applies to the source code only and does **not** grant permission to use the **HaleHound™** trademark, logo, or branding to market, endorse, or sell derivative or competing products without prior written permission.
