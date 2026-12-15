"""Build index.html (standalone calculator) and the Excel workbook from data.py + engine.js."""
import json, pathlib, subprocess, sys
from dump_data import dump

here = pathlib.Path(__file__).parent
html = (here / "template.html").read_text(encoding="utf-8")
html = html.replace("<!--GATE-->", (here / "gate.html").read_text(encoding="utf-8"))
html = html.replace("/*DATA*/", json.dumps(dump(), separators=(",", ":")))
html = html.replace("/*ENGINE*/", (here / "engine.js").read_text(encoding="utf-8"))
(here / "index.html").write_text(html, encoding="utf-8")
print("wrote index.html", len(html), "bytes")
subprocess.run([sys.executable, str(here / "build_xlsx.py"), str(here / "cow-ration-calculator.xlsx")], check=True)

# Deployable static site for projects.lynnhamad.com (Cloudflare Pages): ../site
import shutil
site = here.parent / "site"
(site / "cow-ration").mkdir(parents=True, exist_ok=True)
shutil.copy(here.parent / "home.html", site / "index.html")
for name in ("index.html", "cow-ration-calculator.xlsx"):
    shutil.copy(here / name, site / "cow-ration" / name)
print("site ready:", site)
