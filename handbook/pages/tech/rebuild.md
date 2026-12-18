# Rebuild the files

## What you need

- Python 3.12 or newer
- Node 22 or newer, for the website
- Windows with desktop Excel, Word and PowerPoint, only for the steps marked *Office*

```powershell
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
```

## Steps

Run them from the repository root, in this order.

| Step | Command | Needs |
| --- | --- | --- |
| 1. Dataset and CSV files | `.\.venv\Scripts\python data\generator\generate.py` | Python |
| 2. Workbook | `.\.venv\Scripts\python analytics\excel\build_workbook.py` | Python |
| 3. Pivots, slicers, Power Query and scenarios | `.\.venv\Scripts\python analytics\excel\enhance_workbook.py` | Office |
| 4. Check the workbook | `.\.venv\Scripts\python analytics\excel\verify_workbook.py` | Python |
| 5. Power BI project | `.\.venv\Scripts\python analytics\power-bi\build_powerbi.py` | Python |
| 6. Deck | `.\.venv\Scripts\python presentations\build_deck.py` | Python |
| 7. Status report and governance pages | `.\.venv\Scripts\python governance\build_governance.py` | Python |
| 8. PDF files | `.\.venv\Scripts\python tools\export_pdfs.py` | Office |
| 9. Downloads for the website | `.\.venv\Scripts\python tools\package_downloads.py` | Office |

Step 9 also removes the Office user name and local paths from the files before it copies them.

## Website

```powershell
cd web
npm ci
npm run dev
```

`npm test` runs the calculation tests and `npm run build` writes the static site to `web/dist`.

## Handbook

```powershell
.\.venv\Scripts\pip install -r handbook\requirements.txt
.\.venv\Scripts\python -m mkdocs serve -f handbook\mkdocs.yml
```

## If something looks wrong

| Problem | Cause |
| --- | --- |
| Formulas in the workbook show no values | Step 3 was skipped. Excel calculates the values when that step opens and saves the file |
| Power BI shows no data | The project is saved without data. Refresh it, and check the `DataFolder` parameter |
| A manual change to the report disappeared | `build_powerbi.py` rewrites the whole `pbip` folder. Change `build_report.py` instead |
| Numbers changed after step 1 | The generator ran with another `--seed`. The published files use 42 |
