"""Build public/CV_Lawal_Mankchoud.pdf from cv/cv.html, then validate it.

Usage:
  python scripts/build_cv.py          # build + check
  python scripts/build_cv.py --check  # check the committed PDF only (used by CI)
"""
import sys
from pathlib import Path
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "cv" / "cv.html"
OUT = ROOT / "public" / "CV_Lawal_Mankchoud.pdf"

EXPECTED_PAGES = 2
EXPECTED_LINKS = {
    "mailto:lawalremi20@gmail.com",
    "https://www.linkedin.com/in/lawal-mankchoud",
    "https://github.com/mankchoud",
    "https://m-lawal-portfolio.vercel.app/",
}
MUST_CONTAIN = ["alternance", "convention de stage alterné"]
MUST_NOT_CONTAIN = ["un stage alterné"]

def build(pdf_path: Path) -> None:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(SRC.as_uri())
        page.evaluate("document.fonts.ready")
        page.pdf(path=str(pdf_path), format="A4", print_background=True,
                 prefer_css_page_size=True)
        browser.close()


def check(pdf_path: Path) -> list[str]:
    errors = []
    reader = PdfReader(str(pdf_path))
    if len(reader.pages) != EXPECTED_PAGES:
        errors.append(f"{len(reader.pages)} pages, expected {EXPECTED_PAGES}")
    text = " ".join(pg.extract_text() or "" for pg in reader.pages).lower()
    for w in MUST_CONTAIN:
        if w.lower() not in text:
            errors.append(f"missing text: {w!r}")
    for w in MUST_NOT_CONTAIN:
        if w.lower() in text:
            errors.append(f"forbidden text found: {w!r}")
    links = set()
    for pg in reader.pages:
        for a in pg.get("/Annots", []) or []:
            uri = a.get_object().get("/A", {}).get("/URI")
            if uri:
                links.add(str(uri))
    for missing in EXPECTED_LINKS - links:
        errors.append(f"missing link: {missing}")
    return errors


if __name__ == "__main__":
    if "--check" in sys.argv:
        target = OUT
    else:
        OUT.parent.mkdir(exist_ok=True)
        build(OUT)
        target = OUT
    errs = check(target)
    if errs:
        print("CV CHECK FAILED")
        for e in errs:
            print(" -", e)
        sys.exit(1)
    print(f"CV OK: {target.name}, {EXPECTED_PAGES} pages, {len(EXPECTED_LINKS)} links")
