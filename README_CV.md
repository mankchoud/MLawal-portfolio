# CV pipeline

Source: `cv/cv.html` (Inter fonts in `cv/fonts/`).
Output: `public/CV_Lawal_Mankchoud.pdf` (served by the "Télécharger mon CV" button).

## Update the CV
```bash
git switch -c cv-update
# edit cv/cv.html
pip install playwright pypdf && playwright install chromium   # first time only
python scripts/build_cv.py        # rebuilds the PDF and checks it
open public/CV_Lawal_Mankchoud.pdf
git add cv public/CV_Lawal_Mankchoud.pdf
git commit -m "CV: <what changed>"
git push -u origin cv-update      # then open the PR; the "CV" check must go green
```
The check fails if: not 2 pages, one of the 4 links is missing, "alternance" is missing, or "stage alterné" appears.
