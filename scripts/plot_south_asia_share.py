"""Render desktop, large-screen, and Facebook electricity-share PNGs."""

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
VERSIONS = {
    "desktop": {"figsize": (12, 11), "dpi": 180, "font_size": 12},
    "large_screen": {"figsize": (15, 13), "dpi": 220, "font_size": 16},
    "facebook": {"figsize": (10, 12.5), "dpi": 108, "font_size": 15},
}
THEMES = {
    "light": {
        "background": "#f1f5f4", "panel": "#ffffff", "text": "#172f37",
        "secondary": "#405552", "grid": "#dbe5e2", "series": ("#007d69", "#92513c"),
    },
    "dark": {
        "background": "#101b23", "panel": "#192a35", "text": "#f1f7fa",
        "secondary": "#bfd0db", "grid": "#39505d", "series": ("#64e0ba", "#ffa586"),
    },
}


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


def draw_metric(mix, label, version, *, figsize, dpi, font_size, countries=COUNTRIES,
                scope="South Asia", subtitle="Renewable and non-renewable share within each country",
                theme="light", output=None):
    years = mix.index.get_level_values("year")
    mobile = version == "facebook"
    left = .12
    colors = THEMES[theme]
    rows = (len(countries) + 1) // 2
    fig = plt.figure(figsize=figsize, facecolor=colors["background"])
    grid = fig.add_gridspec(rows, 2, left=left, right=.93, top=.82,
                           bottom=.15 if mobile else .12, hspace=.78 if rows == 4 else 1.0,
                           wspace=.32)
    fig.suptitle(f"{scope} | Electricity {label.lower()}", x=left, y=.972,
                 ha="left", fontsize=24, fontweight="bold", color=colors["text"])
    fig.text(left, .912, subtitle, fontsize=15, fontweight="bold", color=colors["text"])

    for index, country in enumerate(countries):
        ax = fig.add_subplot(grid[index // 2, index % 2], facecolor=colors["panel"])
        country_mix = mix.loc[country]
        for (technology, name), color in zip(TECHNOLOGIES.items(), colors["series"]):
            ax.plot(country_mix.index, country_mix[technology], label=name, color=color,
                    linewidth=2, marker=".", markersize=3)
        ax.set_title(country, loc="left", fontweight="bold", fontsize=font_size + 2,
                     color=colors["text"])
        if index == 0:
            fig.legend(*ax.get_legend_handles_labels(), loc="upper left",
                       bbox_to_anchor=(left, .896), borderaxespad=0,
                       ncol=2, frameon=False, fontsize=font_size, labelcolor=colors["text"])

    for ax in fig.axes:
        ax.set_xlim(years.min() - .35, years.max() + .35)
        ax.set_ylim(-2, 102)
        ax.xaxis.set_major_locator(MultipleLocator(10 if mobile else 5))
        ax.yaxis.set_major_locator(MultipleLocator(25))
        ax.yaxis.set_major_formatter(PercentFormatter())
        ax.tick_params(axis="both", labelsize=font_size, colors=colors["text"])
        ax.set_axisbelow(True)
        ax.grid(axis="y", color=colors["grid"], linewidth=.8)
        ax.spines[["top", "right"]].set_visible(False)
        ax.spines[["bottom", "left"]].set_color(colors["secondary"])
    fig.text(left, .085 if mobile else .065,
             "All grid connections. Gaps indicate unavailable shares.",
             fontsize=font_size, color=colors["secondary"])
    credit = "Data Source: International Renewable Energy Agency (IRENA),"
    credit += ("\n" if mobile else " ") + "Analyzed by: Abdul Aziz Pervez"
    fig.text(left, .032, credit, fontsize=font_size, color=colors["secondary"])
    if output is None:
        output = REPORTS / f"south_asia_{label.lower().replace(' ', '_')}_share_{version}.png"
    fig.savefig(output, dpi=dpi)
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
        for version, style in VERSIONS.items():
            draw_metric(mix.loc[metric], label, version, **style)


if __name__ == "__main__":
    main()
