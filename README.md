# Clinical Discharge Summary Agent

Streamlit app for working with clinical discharge-summary data and Synthea-generated CSV datasets.

## Project Layout

- `app_mk2.py` - main app entrypoint
- `requirements.txt` - Python dependencies
- `10k_synthea_covid19_csv/` - Synthea COVID-19 dataset and analysis assets

## Setup

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Run the app:

   ```bash
   streamlit run app_mk2.py
   ```

## Data

The `10k_synthea_covid19_csv/` folder contains the Synthea CSV files used by the app, along with the bundled HTML analysis report.
