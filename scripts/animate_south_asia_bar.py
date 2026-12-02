"""Rank South Asian countries by annual renewable electricity share."""

import matplotlib
from matplotlib import pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.ticker import MultipleLocator, PercentFormatter

from animate_south_asia_share import COLORS, load_race_series
from plot_south_asia_share import COUNTRIES, REPORTS, ROOT


def render_race(shares, label, output, *, title, top_n, colors):
    fig, ax = plt.subplots(figsize=(10.4, 5.8), facecolor="#f1f5f4")
    fig.subplots_adjust(left=.17, right=.92, bottom=.16, top=.78)
    fig.text(.09, .92, title,
             fontsize=21, fontweight="bold", color="#172f37")
    fig.text(.09, .85, f"Share of each country’s electricity {label.lower()}",
             fontsize=12, color="#405552")
    year_label = fig.text(.92, .85, "", ha="right", fontsize=17,
                          fontweight="bold", color="#172f37")
    notes = fig.text(.09, .07, "", fontsize=9, color="#405552")
    fig.text(.09, .035,
             "Source: International Renewable Energy Agency (IRENA), Analyzed by: Abdul Aziz Pervez",
             fontsize=9, color="#405552")

    def advance(frame):
        year = shares.index[frame]
        ranked = shares.iloc[frame].dropna().sort_values(ascending=False, kind="stable")
        year_label.set_text(str(year))
        missing = len(shares.columns) - len(ranked)
        notes.set_text(f"Countries or areas without a reported share: {missing}" if missing else "")
        ranked = ranked.head(top_n)
        ax.clear()
        ax.set(xlim=(0, 111), ylim=(top_n - .5, -.5))
        ax.xaxis.set_major_locator(MultipleLocator(20))
        ax.xaxis.set_major_formatter(PercentFormatter())
        ax.set_axisbelow(True)
        ax.grid(axis="x", color="#dbe5e2")
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0, pad=8)
        positions = range(len(ranked))
        ax.barh(positions, ranked, color=[colors[country] for country in ranked.index],
                height=.72)
        ax.set_yticks(positions, ranked.index)
        for position, share in enumerate(ranked):
            ax.text(share + 1.5, position, f"{share:.1f}%", va="center",
                    fontsize=10, color="#172f37")

    animation = FuncAnimation(fig, advance, frames=len(shares), cache_frame_data=False)
    try:
        animation.save(output, writer=PillowWriter(fps=3), dpi=100)
    finally:
        plt.close(fig)
    print(output.relative_to(ROOT))


def main():
    matplotlib.use("Agg")
    REPORTS.mkdir(parents=True, exist_ok=True)
    for label, shares in load_race_series():
        filename = f"south_asia_{label.lower().replace(' ', '_')}_bar_race.gif"
        render_race(shares, label, REPORTS / filename,
                    title="South Asia | Renewable electricity share",
                    top_n=len(COUNTRIES), colors=dict(zip(COUNTRIES, COLORS)))


if __name__ == "__main__":
    main()
