"""Combine electricity exports into a long-format UTF-8 CSV."""

import csv
import io
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path
from tempfile import NamedTemporaryFile

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "data/processed/electricity_master.csv"
RAW_HEADER = ["Country/area", "Technology", "Data Type", "Grid connection",
              "Year", "Electricity statistics"]
FIELDS = ["country_area", "technology", "metric", "grid_connection", "year",
          "unit", "value", "source_file"]


def export_rows(path):
    data = path.read_bytes()
    try:
        content = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        content = data.decode("cp1252")
    reader = csv.reader(io.StringIO(content, newline=""), strict=True)
    for row in reader:
        if row == RAW_HEADER:
            break
        if row and (len(row) != 1 or not row[0].startswith("Electricity statistics by ")):
            raise ValueError(f"{path.name}:{reader.line_num}: unexpected header")
    else:
        raise ValueError(f"{path.name}: missing data header")
    for row in reader:
        if not row:
            continue
        location = f"{path.name}:{reader.line_num}"
        if len(row) != len(RAW_HEADER):
            raise ValueError(f"{location}: expected {len(RAW_HEADER)} columns")
        country, technology, data_type, grid, year, value = (field.strip() for field in row)
        match = re.fullmatch(r"(.+) \(([^()]+)\)", data_type)
        if not match or not re.fullmatch(r"[0-9]{4}", year) or not all((country, technology, grid)):
            raise ValueError(f"{location}: invalid observation dimensions")
        metric, unit = match.groups()
        if value in {"..", ""}:
            value = ""
        else:
            try:
                if not Decimal(value).is_finite():
                    raise InvalidOperation
            except InvalidOperation as exc:
                raise ValueError(f"{location}: invalid value {value!r}") from exc
        yield (country, technology, metric, grid, int(year), unit), value, location


def main():
    sources = sorted((ROOT / "data/raw").glob("*.csv"))
    if not sources:
        raise SystemExit("No CSV exports found in data/raw.")
    observations = {}
    for path in sources:
        for key, value, location in export_rows(path):
            if key in observations:
                previous, source = observations[key]
                if not (previous == value or previous and value and Decimal(previous) == Decimal(value)):
                    raise ValueError(f"{location}: conflicting value for {key}, previously in {source}")
                continue
            observations[key] = value, path.name
    if not observations:
        raise SystemExit("No observations found in the exports.")

    MASTER.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=MASTER.parent, delete=False) as temp:
        staging = Path(temp.name)
    try:
        with staging.open("w", encoding="utf-8-sig", newline="") as output:
            writer = csv.writer(output, lineterminator="\n")
            writer.writerow(FIELDS)
            for key in sorted(observations):
                writer.writerow((*key, *observations[key]))
        staging.replace(MASTER)
    finally:
        staging.unlink(missing_ok=True)

    years = {key[4] for key in observations}
    missing = sum(value == "" for value, _ in observations.values())
    print(f"{len(observations):,} rows, {missing:,} missing values, "
          f"{len(years)} years ({min(years)}–{max(years)})")
    print(MASTER.relative_to(ROOT))


if __name__ == "__main__":
    main()
