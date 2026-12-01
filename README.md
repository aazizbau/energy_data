# Electricity statistics, 2000–2025

The project combines 13 two-year electricity exports into one annual dataset. It includes 224 countries and areas, 26 technology categories, two metrics, and three grid connection categories.

## Build and explore

From the project directory, run these commands with Python 3.10 or newer. No Python packages or environment variables are required.

```powershell
python scripts/build_master.py
python scripts/build_report.py
```

Open `reports/electricity.html` in a browser. The report works offline. Select a metric, technology, and grid connection, then compare up to three countries or areas over time. The ranking shows the top 5, 10, or 20 for each year. Use **Play** to animate the rankings through the latest year with observations, or browse individual years with the slider. The 2025 exports contain installed capacity values, while all 2025 electricity generation values are missing.

The master CSV is at `data/processed/electricity_master.csv`. Its 908,544 data rows fit on one Excel worksheet. Import it as UTF-8 with a comma delimiter, or use it in pandas, R, SQL, or a BI tool.

## Master CSV fields

| Field | Meaning |
| --- | --- |
| `country_area` | Country or area label from the export |
| `technology` | Source technology or published total |
| `metric` | Electricity Generation or Electrical Installed Capacity |
| `grid_connection` | All, On-grid, or Off-grid |
| `year` | Calendar year |
| `unit` | GWh for generation or MW for capacity |
| `value` | Numeric source observation, or blank for missing data |
| `source_file` | Raw CSV filename |

An observation is identified by the first six columns. The script collapses identical observations from overlapping exports and stops on conflicting values. It converts the source marker `..` to a blank and preserves reported zeros. This release has 189,929 numeric observations and 718,615 blanks.

For aggregation, use the source's `All` grid series or work with its grid components. Adding `All` to On-grid and Off-grid double counts. Likewise, use the published `Total Renewable` or `Total Non-Renewable` series for those totals. Several technology labels overlap with their component categories. Keep generation and capacity in separate calculations.

## Project layout

| Path | Contents |
| --- | --- |
| `data/raw/` | Original two-year exports |
| `data/processed/` | Generated master CSV |
| `scripts/` | Build scripts and offline report template |
| `reports/` | Generated interactive report |
| `.github/workflows/` | Build checks on push and pull requests |
| `.env.example` | Tracked placeholder for optional local configuration |

## GitHub

The repository is configured to track the raw exports and build sources. Generated outputs and the local `.env` are ignored. A GitHub Actions workflow rebuilds both deliverables on pushes and pull requests.

With Git installed, create an empty GitHub repository of your chosen visibility and replace the example remote URL before running these commands from the project directory.

```powershell
git init -b main
git add .
git commit -m "Build electricity master dataset and analysis report"
git remote add origin https://github.com/YOUR-ACCOUNT/YOUR-REPOSITORY.git
git push -u origin main
```
