# XYZ – Prop Trading Firm Homepage

A single-page, English-only homepage for a prop trading firm ("XYZ"): cinematic chess hero, interactive rules, payout calculator, platform showroom and more. Black / `#191919` / white with red `#D91F36` / `#F02B42`.

## Files

| Path | What it is |
|---|---|
| `index.html` | **The full interactive site.** One self-contained file (runtime inlined). Open it in a browser or host it as-is. |
| `static.html` | Pre-rendered snapshot with no JavaScript. Tabs, the platform switcher and Replay are done with plain CSS. Calculator and forms are not interactive here. Use only where scripts are blocked. |
| `source/Main.dc.html` | Editable source in the Design-canvas (`.dc.html`) format. |
| `source/support.js` | The runtime that `Main.dc.html` loads (`<script src="./support.js">`). Keep it next to the source file to open the source directly. |
| `tools/chess-hero/` | Python generator for the chess hero CSS/HTML (`chess.py`) and the cropped piece images (`assets/`). Reference only. |

## Run locally

Just open `index.html`. For a local server:

```bash
python3 -m http.server 8000
# then visit http://localhost:8000
```

## Publish with GitHub Pages

1. Create a new repository and push these files to the `main` branch.
2. Repo **Settings → Pages → Build and deployment → Deploy from a branch → `main` / `(root)`**.
3. Your site will be at `https://<your-username>.github.io/<repo-name>/`.

```bash
git init
git add .
git commit -m "Initial commit: XYZ homepage"
git branch -M main
git remote add origin https://github.com/<your-username>/<repo-name>.git
git push -u origin main
```

## Notes

- Fonts load from Google Fonts, so an internet connection is needed for the intended typography.
- Contact details, address and legal text in the page are placeholders; replace them before launch.
- Animations respect `prefers-reduced-motion`.
