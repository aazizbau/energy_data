"""Animate the annual top ten countries and areas by renewable electricity share."""

import matplotlib

from animate_south_asia_bar import render_race
from animate_south_asia_share import load_race_series
from plot_south_asia_share import REPORTS


def main():
    matplotlib.use("Agg")
    REPORTS.mkdir(parents=True, exist_ok=True)
    series = list(load_race_series(countries=None))
    top_n = 10
    contenders = sorted({area for _, shares in series for _, year in shares.iterrows()
                         for area in year.dropna().nlargest(top_n).index})
    palette = matplotlib.colormaps["tab20"].colors
    colors = {area: palette[index % len(palette)] for index, area in enumerate(contenders)}
    for label, shares in series:
        filename = f"global_{label.lower().replace(' ', '_')}_top_10_bar_race.gif"
        render_race(shares, label, REPORTS / filename,
                    title="Global top 10 | Renewable electricity share",
                    top_n=top_n, colors=colors)


if __name__ == "__main__":
    main()
