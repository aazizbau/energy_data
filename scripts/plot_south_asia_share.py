"""Render electricity-share timelines for eight South Asian countries as PNGs."""

import matplotlib
import pandas as pd
from matplotlib import pyplot as plt
from matplotlib.ticker import MultipleLocator, PercentFormatter

from build_master import MASTER, ROOT

REPORTS = ROOT / "reports"
COUNTRIES = ("Afghanistan", "Bangladesh", "Bhutan", "India", "Maldives",
             "Nepal", "Pakistan", "Sri Lanka")
TECHNOLOGIES = {"Total Renewable": "Renewable", "Total Non-Renewable": "Non-renewable"}
METRICS = {"Electricity Generation": "Generation",
           "Electrical Installed Capacity": "Installed capacity"}


def load_totals(countries=COUNTRIES):
    data = pd.read_csv(MASTER, usecols=["country_area", "technology", "metric",
                                        "grid_connection", "year", "value"])
    data = data[data["technology"].isin(TECHNOLOGIES)
                & data["metric"].isin(METRICS)
                & data["grid_connection"].eq("All")]
    if countries is None:
        countries = sorted(data["country_area"].unique())
    else:
        data = data[data["country_area"].isin(countries)]
    if data.empty:
        raise SystemExit("No matching electricity totals found in the master CSV.")
    years = range(data["year"].min(), data["year"].max() + 1)
    index = pd.MultiIndex.from_product([METRICS, countries, years],
                                       names=["metric", "country_area", "year"])
    return (data.pivot(index=index.names, columns="technology", values="value")
            .reindex(index=index, columns=list(TECHNOLOGIES))
            .sort_index())


def draw_metric(mix, label):
    years = mix.index.get_level_values("year")
    fig = plt.figure(figsize=(12, 11), facecolor="#f1f5f4")
    grid = fig.add_gridspec(4, 2, top=.86, bottom=.11, hspace=.75, wspace=.23)
    fig.suptitle(f"South Asia | Electricity {label.lower()}", x=.125, y=.972,
                 ha="left", fontsize=24, fontweight="bold")
    fig.text(.125, .929, "Renewable and non-renewable share within each country",
             fontsize=15, fontweight="bold")

    for index, country in enumerate(COUNTRIES):
        ax = fig.add_subplot(grid[index // 2, index % 2])
        country_mix = mix.loc[country]
        for (technology, name), color in zip(TECHNOLOGIES.items(), ("#007d69", "#92513c")):
            ax.plot(country_mix.index, country_mix[technology], label=name, color=color,
                    linewidth=2, marker=".", markersize=3)
        ax.set_title(country, loc="left", fontweight="bold")
        if index == 0:
            fig.legend(*ax.get_legend_handles_labels(), loc="upper left",
                       bbox_to_anchor=(.117, .923), ncol=2, frameon=False)

    for ax in fig.axes:
        ax.set_xlim(years.min() - .35, years.max() + .35)
        ax.set_ylim(-2, 102)
        ax.xaxis.set_major_locator(MultipleLocator(5))
        ax.yaxis.set_major_locator(MultipleLocator(25))
        ax.yaxis.set_major_formatter(PercentFormatter())
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#dbe5e2", linewidth=.8)
        ax.spines[["top", "right"]].set_visible(False)
    fig.text(.125, .062, "All grid connections. Gaps indicate unavailable shares.",
             fontsize=10, color="#405552")
    fig.text(.125, .033,
             "Source: International Renewable Energy Agency (IRENA), "
             "Analyzed by: Abdul Aziz Pervez",
             fontsize=11, color="#405552")
    output = REPORTS / f"south_asia_{label.lower().replace(' ', '_')}_share.png"
    fig.savefig(output, dpi=180)
    plt.close(fig)
    print(output.relative_to(ROOT))


def main():
    if not MASTER.is_file():
        raise SystemExit("Run python scripts/build_master.py first.")
    totals = load_totals()
    combined = totals.sum(axis=1, min_count=len(TECHNOLOGIES))
    mix = totals.div(combined.where(combined > 0), axis=0) * 100
    REPORTS.mkdir(parents=True, exist_ok=True)
    matplotlib.use("Agg")
    for metric, label in METRICS.items():
        draw_metric(mix.loc[metric], label)


if __name__ == "__main__":
    main()
