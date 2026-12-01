"""Generate an offline interactive report from the master CSV."""

import csv
import json
from collections import defaultdict

from build_master import MASTER, ROOT

REPORT = ROOT / "reports/electricity.html"
TEMPLATE = ROOT / "scripts/report.html"


def main():
    if not MASTER.is_file():
        raise SystemExit("Run python scripts/build_master.py first.")
    years = set()
    areas = set()
    groups = defaultdict(lambda: defaultdict(dict))
    with MASTER.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            year = int(row["year"])
            area = row["country_area"]
            years.add(year)
            areas.add(area)
            if row["value"]:
                key = (f'{row["metric"]} ({row["unit"]})',
                       row["technology"], row["grid_connection"])
                groups[key][area][year] = float(row["value"])
    if not groups:
        raise SystemExit("The master CSV does not contain numeric observations.")
    years = list(range(min(years), max(years) + 1))
    payload = {
        "years": years,
        "areas": sorted(areas),
        "series": [
            [*key, {area: [values.get(year) for year in years]
                    for area, values in sorted(series.items())}]
            for key, series in sorted(groups.items())
        ],
    }
    template = TEMPLATE.read_text(encoding="utf-8")
    encoded = json.dumps(payload, separators=(",", ":"), allow_nan=False).replace("<", "\\u003c")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(template.replace("/* DATA */ null", encoded), encoding="utf-8")
    print(REPORT.relative_to(ROOT))


if __name__ == "__main__":
    main()
