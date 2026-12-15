# XYZ – Prop Trading Firm Homepage

A single-page, English-only homepage for a prop trading firm ("XYZ"): cinematic chess hero, interactive rules, payout calculator, platform showroom and more. Black / `#191919` / white with red `#D91F36` / `#F02B42`.

## Files

| Path | What it is |
|---|---|
| `index.html` | **The full interactive site, one self-contained file** (runtime inlined, no `support.js` needed). Works at any path, including `/Prop-Trading-Homepage/`. |
| `static.html` | Pre-rendered snapshot with no JavaScript. Only for places where scripts are blocked. |
| `tools/chess-hero/` | Generator for the chess hero (reference only). |

### Why the inlined runtime is escaped (do not "tidy" it)

The runtime re-fetches its own page and treats everything between the **first** `<x-dc` and the **last** `</x-dc>` as the page template. If the inlined runtime contains those literal strings, the template starts inside the runtime code and the browser prints the code as text on a blank page ("second copy of the runtime"). In this `index.html` every such token inside the runtime is written as `\x3c...` so only the real page markup matches. Do not un-escape it, and do not add a second runtime (`support.js`).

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
