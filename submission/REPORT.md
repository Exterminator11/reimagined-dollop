# Using NYC 311 reports to prioritize housing follow-up

Read the four findings below, then open [Figures.html](Figures.html) to see the eight charts offline. For a closer look, [the supporting analysis](findings.md) covers all four experiments. Each notebook includes the code and saved results.

We studied 1,725,894 housing requests filed in 2023–2025. Several tickets can come from the same property, so we asked when counting properties changes where the city would direct staff.

| Question | What we found | Evidence |
|---|---|---|
| Where did reports concentrate? | Lower-income tracts recorded 150 heat requests per 1,000 occupied homes in 2025, compared with 44 in higher-income tracts. For unsanitary conditions, about four more requests per 100 remained open after 14 days in higher-income tracts after adjustment. | [Experiment 1](problem1.ipynb), Figures 1–3 and Tables 1–2 |
| Which complaints arrived together? | Plumbing and unsanitary reports shared a property-month 44% more often than expected after accounting for each lot’s activity. Many arrived within minutes. | [Experiment 2](problem2.ipynb), Figure 4 |
| Where did winter heat complaints return? | The earlier winter map identified 1,774 of 2,530 hotspots in early 2025 (70.1%). Ranking the same number of areas by winter ticket volume found 60.4%. | [Experiment 3](problem3.ipynb), Figures 5–7 and Table 3 |
| How should staff fill a weekly list? | At 47,883 slots, limiting each lot to one slot per week identified 38,932 property-weeks with a later report, compared with 4,737 under ticket ranking. | [Experiment 4](problem4.ipynb), Figure 8 and Tables 4–5 |

A property-week counts a lot once in a given week. A later report is a new ticket at that lot in a selected category during the 30 days starting on the Monday the list was issued. The simulation measured coverage. Whether follow-up improves repairs requires a separate pilot.

## Why the comparison group matters

In a separate 2025 check, dirty-condition and rodent complaints appeared together in **5,410 block-months**. One block-month means one census block observed for one month. Lift is the observed count divided by the count expected if the complaints occurred independently.

| Months included for the same blocks | Block-months | Expected together | Observed together | Lift |
|---|---:|---:|---:|---:|
| Months with a dirty-condition, rodent or sewer report | 69,097 | 10,961 | 5,410 | 0.49 |
| All 12 months, including quiet months | 285,312 | 2,655 | 5,410 | 2.04 |

Adding quiet months left the complaint counts unchanged. It lowered the chance of encountering either complaint in a randomly chosen month. The expected overlap therefore fell, making the same 5,410 cases look unusually frequent. The apparent association depends on which months we compare.

## Reproduce the analysis

Extract the submission ZIP and open a terminal in the folder containing this file. The bundled data includes the historical records needed for follow-up. No downloads of city data or API credentials are required. The tested Python version was 3.14.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r report-requirements.txt
.venv/bin/python reproduce.py
```

The script executes all four notebooks, checks the reported values and rebuilds Figures.html. It prints a summary in the terminal and removes temporary tables and logs automatically. The notebooks retain their saved results.

**Data note.** The archived extract preserves an earlier tract-matching error for comparison. Experiments 1 and 4 rebuild the geographic matches. Use their corrected results for neighborhood analysis. See [data preparation](data_preperation/README.md) for source details.
