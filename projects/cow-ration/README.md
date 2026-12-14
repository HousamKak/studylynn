# Dairy cow ration calculator

Built from the course *Nutrition des Ruminants* (Prof. Chadi Hosri). Two tools, same math:

- `index.html`: standalone web calculator (no build step, no dependencies besides Google Fonts). Upload `index.html` and `cow-ration-calculator.xlsx` together to any static host (e.g. projects.lynnhamad.com/cow-ration/).
- `cow-ration-calculator.xlsx`: Excel version with live formulas. Edit the yellow cells on the Controller sheet.

## Source files

| File | Role |
|---|---|
| `data.py` | All tables transcribed from the PDF (INRA intake, ICAR, A-3, A-6, A-9, A-10, A-11) and the default scenario |
| `engine.js` | Calculation engine used by the web page |
| `template.html` | Web page UI |
| `build_xlsx.py` | Builds the workbook with formulas |
| `scenarios_cli.cjs` | Computes the three scenarios for the default cow (prefills the workbook) |
| `build.py` | Rebuilds both outputs: `python build.py` |

Change a table value in `data.py`, run `python build.py`, and both tools update. The web engine and the Excel formulas were cross-checked on several cows and give identical results.
