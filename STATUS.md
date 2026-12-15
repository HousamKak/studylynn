# STATUS

## Where we stand (2026-12-15)
- study.lynnhamad.com: the study app in `src/`.
- projects.lynnhamad.com: static site in `projects/`. First project: the dairy cow ration calculator (`projects/cow-ration/`).
- Calculator: inputs apply only on Calculate; feeds in % of group or kg DM (no "parts"); 3 scenarios per cow from all course feeds, always meeting 100% of energy (intake above the INRA capacity is flagged); Energy fixed (inverse) tab with suggested rations; Food facts tab and Excel sheet (per 100 g, dry matter or as fed); same math in the Excel file.

- Calculator has a frontend password screen (`projects/cow-ration/gate.html`, live 2026-12-15). Only the sha256 is in the repo; never write the password in any file. Home page is open.

## Running
Nothing local. Both sites are static.

## Next
- Professor to confirm: the NE formula unit (gives Mcal per lb), concentrate DM% (assumed), INRA capacity used as kg DM.
- Excel Scenarios sheet does not re-optimise by itself: use Copy for Excel on the page.

## Rules
- Course tables live only in `projects/cow-ration/data.py`. Change the math in `engine.js` and `build_xlsx.py` together, then compare both.
- `index.html` and the xlsx are built files: edit `template.html`, never `index.html`.
- Course PDFs at the repo root stay untracked.

## How to run
- Calculator: `python projects/cow-ration/build.py` (needs node), then open `projects/site/cow-ration/index.html`.
- Study app: `npm run dev`.

## How to ship
- Calculator: build, then `npx wrangler deploy` inside `projects/`. A git push does not update it.
- Study app: push to `main` (GitHub Pages).
