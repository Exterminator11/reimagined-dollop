# NYC housing service research

Download, merge, and share the project's 311, property, housing-violation and neighborhood data using the [data preparation pipeline](data_preperation/README.md).

## Read the report

Start with [REPORT.md](REPORT.md) for the findings, the four notebooks and instructions for running the analysis. Open [Figures.html](Figures.html) locally to view all eight charts in one place. The bundled data requires no API keys.

## Build a new data extract

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r data_preperation/requirements.txt
```

Create a repository-root `.env` with your **activated** Census key and Kaggle credentials:

```dotenv
CENSUS_API_KEY=your_activated_census_key
KAGGLE_API_TOKEN=your_kaggle_token
KAGGLE_USERNAME=your_kaggle_username
```

The scripts load `.env` automatically; it is excluded from Git. Then verify the sources before starting the full build:

```bash
python data_preperation/check_sources.py
python data_preperation/pipeline.py --publish create
```

Only run the build after all source checks pass. The first upload creates a private dataset at `YOUR_USERNAME/nyc-housing-service-equity`; use `--publish version` for later uploads.

To download the completed dataset:

```bash
python data_preperation/download_kaggle.py
```

See [credential troubleshooting and configuration](data_preperation/README.md#credentials-do-this-first) for Census activation, invalid-key errors, environment-variable precedence, and upload retries.

## Analysis notebooks

[Findings and proposal status](findings.md) links to the four executed notebooks.
Install analysis dependencies with `python -m pip install -r requirements.txt` and run each notebook from the repository root.

The notebooks use the data preparation outputs and raw source cache under `data_preperation/work/`.
Problem 1 also uses the [2020 New York tract Gazetteer](https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2020_Gazetteer/2020_gaz_tracts_36.txt) saved under that work directory. Problem 2 loads the 2020 NYC census block polygons from the work cache or downloads them from NYC Open Data. Problem 4 uses the original 311 cache for the weekly queue's early-2026 follow-up.

The mechanism checks in Problems 1 and 3 also cache NYC 311 resolution messages and NOAA Central Park temperatures. Each notebook fetches its public source if its local copy is missing.
