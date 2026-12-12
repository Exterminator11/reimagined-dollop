"""Regression checks against the published report. Expected values never feed the charts."""

import re
import pandas as pd
import numpy as np


def verify(out, read):
    checks = []

    def check(label, actual, expected, decimals=0):
        observed = np.asarray(actual, dtype=float).ravel()
        reference = np.asarray(expected, dtype=float).ravel()
        passed = observed.shape == reference.shape and np.allclose(
            observed, reference, rtol=0, atol=0.5 * 10 ** (-decimals) + 1e-10
        )
        checks.append(
            dict(
                comparison=label,
                actual=observed.tolist(),
                paper=reference.tolist(),
                decimals=decimals,
                passed=passed,
            )
        )

    heat = "HEAT/HOT WATER"
    quality = read(1, 5).iloc[0]
    check(
        "Cohort, unique IDs and exclusions",
        quality[
            [
                "requests",
                "unique_requests",
                "invalid_timestamps",
                "unmatched_tracts",
                "missing_property",
            ]
        ],
        [1725894, 1725894, 5, 2926, 44050],
    )
    check(
        "Lots linked to multiple tracts",
        read(1, 5, 3).multi_tract_properties,
        [99307, 162],
    )
    geo = read(1, 5, 4).iloc[0]
    check("Example tract", geo.tract_geoid, 36081007500)
    check(
        "Example coordinates",
        geo[["latitude", "longitude"]],
        [40.764684, -73.927184],
        6,
    )
    example = pd.read_csv(
        out / "example_requests.csv",
        parse_dates=["created_date", "closed_date", "next_same_category_report_date"],
    )
    check("Example lot", example.bbl, [4097640082] * 2)
    check(
        "Next report matches repeat",
        int(
            example.next_same_category_report_date.iloc[0]
            == example.created_date.iloc[1]
        ),
        1,
    )
    timestamps = example[["created_date", "closed_date"]].to_numpy().ravel()
    check(
        "Example dates at minute precision",
        pd.DatetimeIndex(timestamps).strftime("%Y%m%d%H%M").astype("int64"),
        [202501051624, 202501081610, 202501151554, 202501181106],
    )
    elapsed = example.created_date.iloc[1] - example.closed_date.iloc[0]
    check(
        "Example interval between six and seven days",
        int(pd.Timedelta(days=6) < elapsed < pd.Timedelta(days=7)),
        1,
    )
    check(
        "Coordinate example lot", pd.read_csv(out / "example_tract.csv").bbl, 4005790036
    )
    annual = read(1, 9)
    check("Figure 1 annual heat counts", annual.loc[heat], [229509, 264750, 315946])
    check(
        "Figure 1 growth (%)",
        100 * (annual.loc[heat, "2025"] / annual.loc[heat, "2023"] - 1),
        38,
    )
    rates = read(1, 9, 3).loc["income_group"].set_index("category").loc[heat]
    check("Table 2 and Figure 2 rates", rates, [150.2, 94.1, 44.3], 1)
    check("Heat rate ratio", rates.Low / rates.High, 3.4, 1)
    log = (out / "problem1.txt").read_text()
    section = (
        log.split("income_group  2023")[-1]
        .split("2025 7-day episodes", 1)[1]
        .splitlines()[:3]
    )
    mix = np.array(
        [[float(x) for x in re.findall(r"-?\d+\.\d+", line)] for line in section]
    )
    check(
        "Table 2 shares, episodes / eligible / all",
        mix,
        [[37.7, 33, 27.9, -9.8], [55.2, 51.7, 43.7, -11.5], [54.5, 50.5, 42.3, -12.2]],
        1,
    )
    pd.DataFrame(
        mix[:, :3],
        index=["7-day episodes", "Eligible tickets", "All tickets"],
        columns=rates.index,
    ).to_csv(out / "heat_shares.csv")
    check("Unadjusted closure gap", read(1, 38).gap_pp.iloc[0], 7.94, 2)
    closure = read(1, 25).iloc[1]
    check("Adjusted sample", closure.requests, 230337)
    check(
        "Figure 3 adjusted gap and interval",
        closure[["high_minus_low_income_pp", "lower_95_pp", "upper_95_pp"]],
        [4.07, 2.60, 5.54],
        2,
    )
    check("Matched resolution messages", read(1, 41).concordant.sum(), 166425)
    path = read(1, 42)
    check(
        "All and access-related gaps",
        path[path.outcome.eq("Delayed and in pathway")]
        .set_index("pathway")
        .loc[["All pathways", "Access or incomplete inspection"], "gap_pp"],
        [3.64, 3.38],
        2,
    )
    check(
        "Heat repeats per event, lot and ticket", read(1, 27, 2).loc[heat], [67, 33, 77]
    )

    rules = read(2, 3).loc["2025 validation"]
    pair = rules[
        (rules["first"] == "PLUMBING") & (rules.second == "UNSANITARY CONDITION")
    ].iloc[0]
    check(
        "Support and confidence (%)",
        pair[["support", "P(second | first)"]] * 100,
        [9.1, 50.8],
        1,
    )
    pairs = read(2, 4)
    quarter = pairs[pairs.stratum == "Q"].set_index("period")
    check(
        "Figure 4 observed and expected",
        quarter.loc["2025 validation", ["observed", "shuffled expectation"]],
        [18418, 12757],
    )
    check(
        "Excess overlap and interval (%)",
        100
        * (
            quarter.loc[
                "2025 validation", ["observed / expected", "95% lower", "95% upper"]
            ]
            - 1
        ),
        [44, 43, 46],
    )
    check(
        "Earlier excess (%)",
        100 * (quarter.loc["Discovery", "observed / expected"] - 1),
        45,
    )
    text = re.sub(r"(?<=\d),(?=\d)", "", (out / "problem2.txt").read_text())
    timing = re.search(
        r"Same five-minute bin: (\d+) observed property-months vs ([\d.]+)", text
    )
    check("Five-minute overlap and shifted comparison", timing.groups(), [12375, 11])
    check(
        "Five-minute share (%)",
        re.search(r"five-minute-bin pair: ([\d.]+)%", text)[1],
        91.2,
        1,
    )
    check(
        "Plumbing first (%)", read(2, 6, 2)["plumbing first share"] * 100, [50, 50, 50]
    )
    block = read(2, 10)
    block = block[(block["first"] == "DIRTY CONDITION") & (block.second == "RODENT")]
    check("Block overlap", block["co-report months"], [5410, 5410])
    check("Block lift", block.lift, [0.49, 2.04], 2)

    for scope, months, expected in [("Active", 69097, 10961), ("All", 285312, 2655)]:
        match = re.search(
            rf"{scope}: (\d+) block-months, (\d+) dirty, (\d+) rodent, (\d+) expected overlaps",
            text,
        )
        if not match:
            raise ValueError(f"Missing {scope} block-month comparison in problem2")
        check(
            f"{scope} months, dirty, rodent, expected overlap",
            match.groups(),
            [months, 37969, 19947, expected],
        )

    winter = read(3, 3, 2)
    check(
        "Table 3 selected and returned; Figure 5 orange subset",
        winter[["selected cells", "returned in 2025 Q1"]],
        [[1822, 1774], [547, 546], [1822, 1551], [1822, 1529], [1275, 1228]],
    )
    check("Winter footprint", read(3, 3, 3).validation_cells.iloc[0], 2530)
    check(
        "Table 3 coverage (%)",
        winter["share of 2025 Q1 footprint"].iloc[:4] * 100,
        [70.1, 21.6, 61.3, 60.4],
        1,
    )
    check("Return rate (%)", winter["share returning"].iloc[0] * 100, 97.4, 1)
    check(
        "2024-only coverage (%)",
        read(3, 9)
        .set_index("ranking")
        .loc["Spatial crowding in 2024", "Q1 footprint coverage"]
        * 100,
        68.5,
        1,
    )
    check(
        "Nine-quarter persistence",
        read(3, 5, 2)["cells in 9+ quarters"],
        [503, 931, 1283],
    )
    weather = read(3, 12)
    row = weather[
        (weather.period == "2025") & (weather.category == heat) & (weather.quarter == 1)
    ].iloc[0]
    check(
        "Figure 7 adjusted change and interval (%)",
        100 * (row[["rate ratio", "lower", "upper"]] - 1),
        [56.5, 48, 65.6],
        1,
    )

    check("Model split sizes", read(4, 3).requests, [438178, 480459, 600008])
    models = read(4, 5, 2)
    check(
        "Table 4 metrics",
        models.loc[
            "2025 test",
            ["average precision", "precision", "recall", "recall at 10%", "Brier"],
        ],
        [
            [0.7588, 0.7803, 0.6888, 0.1403, 0.1975],
            [0.906, 0.8307, 0.7971, 0.1738, 0.1437],
        ],
        4,
    )
    check(
        "Unseen properties",
        models.loc["Unseen property holdout", "average precision"],
        [0.7527, 0.8994],
        4,
    )
    check(
        "Closure-event precision",
        read(4, 7, 4).loc["Distinct closure events", "average precision"],
        0.837,
        3,
    )
    check(
        "Recall by income (%)",
        read(4, 5, 3).set_index("income group").loc[["Low", "High"], "recall"] * 100,
        [82.6, 70.4],
        1,
    )
    q = read(4, 15).loc[["Tickets", "One per property-week"]]
    check(
        "Table 5 slots, reach and later reports",
        q[["slots", "reach", "later"]],
        [[47883, 5174, 4737], [47883, 47883, 38932]],
    )
    check("Figure 8 yield (%)", 100 * q.later / q.reach, [91.6, 81.3], 1)
    check(
        "Extra slots (%)",
        100 * q["multiple-closure-tickets"].iloc[0] / q.slots.iloc[0],
        72.8,
        1,
    )
    check(
        "Ratio and five-week bootstrap interval",
        read(4, 15, 2).iloc[0][["estimate", "lower", "upper"]],
        [8.22, 5.67, 10.76],
        2,
    )
    check(
        "Table 5 cooldown",
        read(4, 12).loc["Recurrence", ["slots", "positive property-weeks"]],
        [47883, 28822],
    )
    alternatives = read(4, 10)
    volume = alternatives[
        (alternatives.strategy == "Prior volume")
        & alternatives["one per property"]
        & (alternatives.rate == 0.1)
    ]["positive property-weeks"].item()
    check(
        "Past volume and two gains",
        [volume, q.later.iloc[1] - volume, q.later.iloc[1] - q.later.iloc[0]],
        [35312, 3620, 34195],
    )
    # Additional comparisons requested in the project proposal.
    groups = read(1, 9, 3)
    for dimension, expected in [
        ("density_group", [41, 127]),
        ("renter_group", [35, 153]),
    ]:
        check(
            dimension + " heat rates",
            groups.loc[dimension].set_index("category").loc[heat, ["Low", "High"]],
            expected,
        )
    medians = read(1, 12, 2)
    check(
        "Unsanitary median closure days",
        medians[
            (medians.dimension == "income_group")
            & (medians.category == "UNSANITARY CONDITION")
        ]
        .set_index("group_name")
        .loc[["Low", "High"], "median_days"],
        [9.5, 12.5],
        1,
    )
    check(
        "Paired vs other properties",
        read(2, 6).sort_values("paired")[["median_units", "median_built"]],
        [[8, 1928], [25, 1928]],
    )
    check("Plumbing and unsanitary lift", pair["lift"], 1.78, 2)
    check(
        "Validation average precision",
        read(4, 5).loc[
            ["Forest", "Tree", "Logistic", "Category-season"], "average precision"
        ],
        [0.8754, 0.8691, 0.8572, 0.7052],
        4,
    )
    check(
        "Mean predicted and observed",
        models.loc["2025 test"].iloc[1][["mean predicted", "observed"]],
        [0.5619, 0.569],
        4,
    )
    check(
        "False positive rates",
        read(4, 5, 3)
        .set_index("income group")
        .loc[["Low", "High"], "false positive rate"]
        * 100,
        [26.8, 14.7],
        1,
    )
    check(
        "Logistic history and violations",
        read(4, 7)["average precision"],
        [0.7845, 0.8915, 0.8907],
        4,
    )
    check(
        "Logistic demographic comparison",
        read(4, 7, 2).loc["2025 test", "average precision"],
        [0.8883, 0.8894],
        4,
    )
    check(
        "Observed 30, 60 and 90 day recurrence",
        read(4, 7, 3)["observed"] * 100,
        [56.9, 64.4, 68.4],
        1,
    )
    capped = alternatives[
        (alternatives.rate == 0.1) & alternatives["one per property"]
    ].set_index("strategy")
    check(
        "Severity and need ranking",
        capped.loc["Severity, recurrence and need", "positive property-weeks"],
        37729,
    )
    check(
        "Lower-income share of slots",
        capped.loc[["Recurrence", "Severity, recurrence and need"], "low-income share"]
        * 100,
        [60.8, 66.6],
        1,
    )
    # The worked example is illustrative. Only the top three scores affect two slots.
    candidates = pd.DataFrame({"lot": ["A", "A", "B"], "score": [0.90, 0.85, 0.80]})
    ranked = candidates.sort_values("score", ascending=False)
    policies = {
        "Tickets": ranked.head(2),
        "Property": ranked.drop_duplicates("lot").head(2),
    }
    example_outcomes = pd.DataFrame(
        {
            name: [len(set(selected.lot) & set(reports)) for reports in ("AB", "A", "")]
            for name, selected in policies.items()
        },
        index=["Both", "Only A", "Neither"],
    )
    example_outcomes.to_csv(out / "illustrative_queue.csv")
    check("Two-slot example", example_outcomes, [[1, 2], [1, 1], [0, 0]])
    results = pd.DataFrame(checks)
    results.to_csv(out / "checks.csv", index=False)
    failures = results[~results.passed]
    if not failures.empty:
        raise ValueError(f"Report mismatches:\n{failures.to_string(index=False)}")
    print(f"{len(results)} report checks passed.")
