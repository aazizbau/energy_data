"""Plot electricity mixes for the ten largest electricity generators."""

import argparse

import matplotlib

from plot_south_asia_share import (
    MASTER, METRICS, REPORTS, TECHNOLOGIES, THEMES, VERSIONS, draw_metric, load_totals,
)


def generation_ranking(combined, requested_year):
    generation = combined.loc["Electricity Generation"].dropna()
    eligible = generation[generation.index.get_level_values("year") <= requested_year]
    if eligible.empty:
        raise SystemExit(f"No complete country generation totals through {requested_year}.")
    year = int(eligible.index.get_level_values("year").max())
    ranked = eligible.xs(year, level="year").nlargest(10)
    if len(ranked) < 10:
        raise SystemExit(f"Only {len(ranked)} countries or areas have generation totals for {year}.")
    return year, ranked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ranking-year", type=int, default=2025,
                        help="Use this year or the latest earlier year with generation data (default: 2025).")
    args = parser.parse_args()
    if not MASTER.is_file():
        raise SystemExit("Run python scripts/build_master.py first.")

    totals = load_totals(countries=None)
    combined = totals.sum(axis=1, min_count=len(TECHNOLOGIES))
    year, ranking = generation_ranking(combined, args.ranking_year)
    countries = list(ranking.index)
    ranked_names = {country: f"{rank}. {country}"
                    for rank, country in enumerate(countries, start=1)}
    subtitle = "Ranked by total generation of electricity"
    if year != args.ranking_year:
        print(f"No generation totals for {args.ranking_year}. Ranking uses {year}.")
    print(ranking.to_string(float_format=lambda value: f"{value:,.2f} GWh"))

    mix = totals.div(combined.where(combined > 0), axis=0) * 100
    REPORTS.mkdir(parents=True, exist_ok=True)
    matplotlib.use("Agg")
    for metric, label in METRICS.items():
        shares = mix.loc[metric].loc[countries].rename(index=ranked_names, level="country_area")
        available_years = shares.dropna(how="all").index.get_level_values("year")
        if available_years.empty:
            raise SystemExit(f"No shares for {label.lower()} among the selected countries.")
        shares = shares[shares.index.get_level_values("year") <= available_years.max()]
        name = label.lower().replace(" ", "_")
        for version, style in VERSIONS.items():
            for theme in THEMES:
                output = REPORTS / f"top10_{year}_{name}_share_{version}_{theme}.png"
                draw_metric(shares, label, version, countries=list(ranked_names.values()), scope="Global top 10",
                            subtitle=subtitle, theme=theme, output=output, **style)


if __name__ == "__main__":
    main()
