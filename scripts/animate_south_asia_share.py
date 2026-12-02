"""Animate the renewable electricity share within each South Asian country."""

import matplotlib
from matplotlib import pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.ticker import MultipleLocator, PercentFormatter

from plot_south_asia_share import COUNTRIES, MASTER, METRICS, REPORTS, ROOT, load_totals

COLORS = ("#235789", "#a83f26", "#087561", "#99388a",
          "#946000", "#4758a7", "#b23e60", "#576d1b")


def render_race(shares, label, output):
    years = shares.index
    chart, ax = plt.subplots(figsize=(10.4, 5.8), facecolor="#f1f5f4")
    chart.subplots_adjust(left=.09, right=.79, bottom=.17, top=.77)
    chart.text(.09, .92, "South Asia | Renewable electricity share",
               fontsize=21, fontweight="bold", color="#172f37")
    chart.text(.09, .85, f"Share of each country’s electricity {label.lower()}",
               fontsize=12, color="#405552")
    year_label = chart.text(.79, .85, "", ha="right", fontsize=16,
                            fontweight="bold", color="#172f37")
    chart.text(.09, .03,
               "Source: International Renewable Energy Agency (IRENA), Analyzed by: Abdul Aziz Pervez",
               fontsize=9, color="#405552")
    ax.set(xlim=(years.min() - .4, years.max() + .4), ylim=(-2, 102), xlabel="Year")
    ax.xaxis.set_major_locator(MultipleLocator(5))
    ax.yaxis.set_major_locator(MultipleLocator(20))
    ax.yaxis.set_major_formatter(PercentFormatter())
    ax.grid(axis="y", color="#dbe5e2")
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)

    lines = []
    markers = []
    for country, color in zip(COUNTRIES, COLORS):
        line, = ax.plot([], [], color=color, linewidth=2, label=country)
        marker, = ax.plot([], [], color=color, marker="o", markersize=5, linestyle="none")
        lines.append(line)
        markers.append(marker)
    ax.legend(loc="upper left", bbox_to_anchor=(1.02, 1), frameon=False, title="Country")

    def advance(frame):
        year = years[frame]
        year_label.set_text(str(year))
        for country, line, marker in zip(COUNTRIES, lines, markers):
            values = shares[country].iloc[:frame + 1]
            line.set_data(values.index, values)
            current = values.iloc[-1]
            marker.set_data([year], [current])

    animation = FuncAnimation(chart, advance, frames=len(years), cache_frame_data=False)
    try:
        animation.save(output, writer=PillowWriter(fps=3), dpi=100)
    finally:
        plt.close(chart)
    print(output.relative_to(ROOT))


def load_race_series(countries=COUNTRIES):
    if not MASTER.is_file():
        raise SystemExit("Run python scripts/build_master.py first.")
    totals = load_totals(countries)
    combined = totals.sum(axis=1, min_count=totals.shape[1])
    renewable_share = totals["Total Renewable"].div(combined.where(combined > 0)) * 100
    for metric, label in METRICS.items():
        shares = renewable_share.loc[metric].unstack("country_area")
        if countries is not None:
            shares = shares.reindex(columns=countries)
        available = shares.dropna(how="all")
        if available.empty:
            print(f"No reported renewable shares for {label.lower()}.")
            continue
        yield label, shares.loc[available.index.min():available.index.max()]


def main():
    matplotlib.use("Agg")
    REPORTS.mkdir(parents=True, exist_ok=True)
    for label, shares in load_race_series():
        filename = f"south_asia_{label.lower().replace(' ', '_')}_share_race.gif"
        render_race(shares, label, REPORTS / filename)


if __name__ == "__main__":
    main()
