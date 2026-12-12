"""Execute the four project notebooks from source and collect report evidence."""

import os
from tempfile import TemporaryDirectory
import sys
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def execute(number, out):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import pandas as pd
    import IPython.display

    notebook = ROOT / f"problem{number}.ipynb"
    directory = out / f"problem{number}"
    directory.mkdir(parents=True, exist_ok=True)
    namespace = {"__name__": "__main__"}

    def capture(value, *args, **kwargs):
        nonlocal table
        table += 1
        if isinstance(value, (pd.DataFrame, pd.Series)):
            value.to_csv(directory / f"cell_{index:02d}_{table}.csv")
        else:
            print(value)

    def plot():
        nonlocal chart
        chart += 1
        plt.gcf().savefig(
            directory / f"cell_{index:02d}_{chart}.png", dpi=200, bbox_inches="tight"
        )
        plt.close("all")

    IPython.display.display = capture
    plt.show = plot
    for index, cell in enumerate(json.loads(notebook.read_text())["cells"]):
        if cell["cell_type"] != "code":
            continue
        table = chart = 0
        print(f"{notebook.name} cell {index}", flush=True)
        code = compile("".join(cell["source"]), f"{notebook.name}:{index}", "exec")
        exec(code, namespace)


def main():
    if not (ROOT / "data_preperation/work/housing.duckdb").exists():
        raise SystemExit(
            "Extract submission.zip and run reproduce.py inside submission/. See REPORT.md."
        )
    with TemporaryDirectory(prefix="nyc311-") as temporary:
        out = Path(temporary)
        os.environ.setdefault("MPLCONFIGDIR", str(out / "matplotlib"))
        for number in range(1, 5):
            print(f"Running problem{number}.ipynb", flush=True)
            with (out / f"problem{number}.txt").open("w") as log:
                subprocess.run(
                    [
                        sys.executable,
                        "-u",
                        __file__,
                        "--execute",
                        str(number),
                        temporary,
                    ],
                    stdout=log,
                    check=True,
                )
        from report_figures import build

        build(out)


if __name__ == "__main__":
    os.chdir(ROOT)
    if len(sys.argv) == 4 and sys.argv[1] == "--execute":
        execute(int(sys.argv[2]), Path(sys.argv[3]))
    else:
        main()
