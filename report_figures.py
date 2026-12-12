"""Build the eight report figures from freshly computed notebook outputs and source records."""

import shutil
from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent


def plot_gaps(data, path):
    """Show both adjusted outcomes on a common percentage-point scale."""
    order = ["HEAT/HOT WATER", "PLUMBING", "UNSANITARY CONDITION"]
    estimates = data[data.model.eq("+ complaint detail")]
    fig, ax = plt.subplots(figsize=(9, 3.65))
    fig.subplots_adjust(left=0.245, right=0.965, bottom=0.24, top=0.79)
    ax.axhspan(0.5, 1.5, color="#f2f6f8")
    ax.axvline(0, color="#586471", lw=1.3)
    for outcome, offset, label, color, marker in [
        ("not_closed_14d", 0.16, "Still open at 14 days", "#994218", "o"),
        ("recurrence_30d", -0.16, "Repeat within 30 days", "#006b78", "D"),
    ]:
        subset = (
            estimates[estimates.outcome.eq(outcome)].set_index("category").loc[order]
        )
        x = subset.high_minus_low_income_pp
        y = np.arange(2, -1, -1) + offset
        ax.errorbar(
            x,
            y,
            xerr=[x - subset.lower_95_pp, subset.upper_95_pp - x],
            fmt=marker,
            label=label,
            color=color,
            lw=2.3,
            capsize=4,
            ms=7,
        )
        for v, hi, yi in zip(x, subset.upper_95_pp, y):
            ax.text(
                max(hi, 0) + 0.18,
                yi,
                f"{v:+.2f}".replace("-", "−"),
                va="center",
                fontsize=12.5,
                color=color,
                weight="bold",
            )
    ax.set(
        yticks=[2, 1, 0],
        yticklabels=["Heat / hot water", "Plumbing", "Unsanitary"],
        ylim=(-0.5, 2.5),
        xlim=(-4, 7.4),
        xticks=[-4, -2, 0, 2, 4, 6],
    )
    ax.tick_params(length=0, labelsize=13, pad=8)
    ax.spines[:].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#d8e0e5")
    fig.legend(loc="upper center", ncol=2, frameon=False, fontsize=13)
    fig.text(
        0.5,
        0.025,
        "Higher-income minus lower-income tracts (percentage points)",
        ha="center",
        fontsize=13,
    )
    fig.savefig(path, dpi=210)
    plt.close(fig)


def build(out):
    def read(problem, cell, item=1):
        return pd.read_csv(
            out / f"problem{problem}/cell_{cell:02d}_{item}.csv", index_col=0
        )

    annual = read(1, 9)
    fig, ax = plt.subplots(figsize=(9, 3.5), layout="constrained")
    for category in annual.sort_values("2025", ascending=False).index:
        ax.plot(
            annual.columns,
            annual.loc[category] / 1000,
            marker="o",
            label=category.capitalize(),
        )
    ax.set(
        title="Heat and hot-water requests led the increase",
        ylabel="Requests (thousands)",
    )
    ax.legend(loc="upper left", bbox_to_anchor=(1, 1), frameon=False)
    fig.savefig(out / "figure_1.png", dpi=200)
    plt.close(fig)

    rates = (
        read(1, 9, 3).loc["income_group"].set_index("category").loc["HEAT/HOT WATER"]
    )
    fig, ax = plt.subplots(figsize=(8, 3), layout="constrained")
    bars = ax.barh(
        ["Lower income", "Middle income", "Higher income"],
        rates,
        color=["#146d80", "#638b9a", "#a3bbc2"],
    )
    ax.invert_yaxis()
    ax.set(
        xlim=(0, max(rates) * 1.15),
        xlabel="2025 heat requests per 1,000 occupied homes",
        title="Heat reporting by tract income",
    )
    ax.bar_label(bars, fmt="%.1f", padding=5)
    fig.savefig(out / "figure_2.png", dpi=200)
    plt.close(fig)

    plot_gaps(read(1, 23, 2), out / "figure_3.png")
    shutil.copyfile(out / "problem3/cell_06_1.png", out / "figure_5.png")
    pairs = read(2, 4)
    row = pairs.loc[
        (pairs.stratum == "Q") & (pairs.period == "2025 validation")
    ].squeeze()
    counts = [row.observed, row["shuffled expectation"]]
    con = duckdb.connect(config={"threads": 4})
    con.read_parquet(
        ROOT / "data_preperation/work/final/nyc_housing_merged.parquet"
    ).create_view("complaints")
    daily = con.sql("""
     SELECT created_date::DATE AS day, count(DISTINCT bbl) AS lots FROM complaints
     WHERE agency='HPD' AND has_valid_timestamps AND has_valid_coordinates
       AND bbl IS NOT NULL AND category_standardized='HEAT/HOT WATER'
     GROUP BY ALL ORDER BY day
    """).df()
    weather = (
        pd.read_csv(
            ROOT / "data_preperation/work/raw/noaa-central-park-2023-2025.csv",
            parse_dates=["DATE"],
        )
        .rename(columns={"DATE": "day"})
        .sort_values("day")
    )
    weather["temp"] = ((weather.TMAX + weather.TMIN) / 2).rolling(2).mean()
    daily = (
        weather.iloc[1:][["day", "temp"]]
        .merge(daily, on="day", how="left", validate="one_to_one")
        .fillna({"lots": 0})
    )
    assert len(daily) == 1096 and daily.temp.notna().all()
    daily["year"] = daily.day.dt.year
    daily["month"] = daily.day.dt.month
    daily["rolling"] = daily.lots.rolling(7, min_periods=7).mean()
    daily.to_csv(out / "daily.csv", index=False)
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 11,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.labelcolor": "#1d2939",
            "text.color": "#1d2939",
            "axes.edgecolor": "#98a2b3",
            "xtick.color": "#344054",
            "ytick.color": "#344054",
        }
    )
    colors = ["#147b88", "#b35a23", "#273f80"]
    fig, ax = plt.subplots(figsize=(7.4, 2.62), layout="constrained")
    for yr, color in zip((2023, 2024, 2025), colors):
        d = daily[daily.year == yr]
        x = d.month + (d.day.dt.day - 1) / d.day.dt.days_in_month
        ax.plot(x, d["rolling"], label=str(yr), lw=1.55, c=color)
    ax.set_xticks(
        np.arange(12) + 1.45, "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    )
    ax.set(xlim=(1, 13), ylim=(0, None), ylabel="Reporting lots per day")
    ax.axvspan(1, 4, color="#e6eff6", zorder=0)
    ax.grid(axis="y", alpha=0.22)
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.legend(loc="upper center", frameon=False, ncol=3)
    fig.savefig(out / "figure_6.png", dpi=225)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.4, 2.85), layout="constrained")
    q = daily[(daily.year == 2025) & (daily.month <= 3)]
    assert len(q) == 90
    for m, label, c in zip((1, 2, 3), ("January", "February", "March"), colors):
        d = q[q.month == m]
        ax.scatter(
            d.temp,
            d.lots,
            s=26,
            alpha=0.77,
            c=c,
            edgecolors="white",
            linewidth=0.45,
            label=label,
        )
    ax.set(
        xlabel="Two-day Central Park temperature (°F)",
        ylabel="Reporting lots per day",
        ylim=(0, None),
    )
    ax.grid(alpha=0.22)
    ax.set_axisbelow(True)
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.legend(frameon=False, loc="upper right", ncol=3, fontsize=9)
    fig.savefig(out / "figure_7.png", dpi=225)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.4, 1.88), layout="constrained")
    ax.barh([1, 0], counts, color=["#273f80", "#85aab0"], height=0.56)
    for y, x in zip([1, 0], counts):
        ax.text(x + 380, y, f"{x:,}", va="center", weight="bold")
    ax.set(
        yticks=[1, 0],
        yticklabels=["Observed", "Expected by chance"],
        xlabel="Property-months with both categories",
        xlim=(0, max(counts) * 1.18),
    )
    ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", alpha=0.2)
    ax.set_axisbelow(True)
    fig.savefig(out / "figure_4.png", dpi=225)
    plt.close(fig)

    sample = con.sql("""
      SELECT request_id, bbl, created_date, closed_date, next_same_category_report_date
      FROM complaints WHERE request_id IN ('63636117','63771333')
      AND category_standardized='HEAT/HOT WATER' ORDER BY created_date
    """).df()
    sample.to_csv(out / "example_requests.csv", index=False)
    geo = read(1, 5, 4).iloc[0]
    lots = con.execute(
        """
        SELECT DISTINCT bbl FROM complaints
        WHERE round(latitude,6)=? AND round(longitude,6)=?
    """,
        [round(geo.latitude, 6), round(geo.longitude, 6)],
    ).df()
    lots.assign(
        latitude=geo.latitude, longitude=geo.longitude, tract_geoid=int(geo.tract_geoid)
    ).to_csv(out / "example_tract.csv", index=False)
    con.close()
    queue = read(4, 15).loc[["Tickets", "One per property-week"]]
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6), layout="constrained")
    for ax, values, title, fmt in [
        (axes[0], queue.reach, "Properties reached each week, summed", "{:,.0f}"),
        (axes[1], queue.later / queue.reach, "Share with a later report", "{:.1%}"),
    ]:
        bars = ax.bar(
            ["Ticket list", "One per property"], values, color=["#94acb5", "#146d80"]
        )
        ax.bar_label(bars, labels=[fmt.format(v) for v in values], padding=4)
        ax.set(title=title, ylim=(0, max(values) * 1.2))
    axes[0].set_ylabel("Property-weeks")
    axes[1].yaxis.set_major_formatter(StrMethodFormatter("{x:.0%}"))
    fig.savefig(out / "figure_8.png", dpi=200)
    plt.close(fig)
    from report_checks import verify

    verify(out, read)
    write_gallery(out)


def write_gallery(out):
    """Package the report plots as one offline document, without external assets."""
    from base64 import b64encode
    from html import escape

    captions = [
        ("Annual complaints", "Heat and hot-water tickets rose 38% from 2023 to 2025."),
        (
            "Heat reports by income",
            "Rates use occupied homes as the denominator. Several reports may come from one home.",
        ),
        (
            "Closure and repeat reports by tract income",
            "Positive gaps mean higher rates in higher-income tracts. Lines mark 95% confidence intervals.",
        ),
        (
            "Plumbing and unsanitary complaints",
            "The comparison holds fixed each category’s number of active months at each lot within each quarter.",
        ),
        (
            "Winter heat hotspots",
            "The earlier map captured 1,774 of 2,530 hotspot cells in early 2025. Blue and orange mark earlier selections.",
        ),
        (
            "Heat reporting through the year",
            "Each line averages daily reporting properties over seven days. Shading marks January through March.",
        ),
        (
            "Weather and reporting",
            "Each dot represents one day in January–March 2025. The chart shows observed counts before adjustment.",
        ),
        (
            "Weekly follow-up",
            "The property cap reached more locations. The proportion with later reports fell, but the number found rose from 4,737 to 38,932.",
        ),
    ]
    html = [
        """<!doctype html><html lang="en"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>NYC 311 housing complaints | Figures</title>
    <style>body{font:17px/1.5 system-ui;color:#183341;max-width:960px;margin:auto;padding:2rem}
    h1,h2{line-height:1.15}article{border-top:1px solid #bacbd0;padding:1rem 0;break-inside:avoid}
    img{width:100%;height:auto}a{color:#086373}nav a{margin-right:1rem;display:inline-block}
    @media print{nav{display:none}img{max-height:68vh;object-fit:contain}}</style>
    <main><h1>NYC 311 housing complaints</h1><nav>"""
    ]
    for n, (title, _) in enumerate(captions, 1):
        html.append(f'<a href="#figure-{n}">{n}. {title}</a>')
    html.append("</nav>")
    for n, (title, caption) in enumerate(captions, 1):
        data = b64encode((out / f"figure_{n}.png").read_bytes()).decode("ascii")
        html.append(
            f'<article id="figure-{n}"><h2>Figure {n}. {title}</h2><p>{caption}</p><img alt="{escape(title)}" src="data:image/png;base64,{data}"></article>'
        )
    html.append("</main></html>")
    (ROOT / "Figures.html").write_text("\n".join(html), encoding="utf-8")
