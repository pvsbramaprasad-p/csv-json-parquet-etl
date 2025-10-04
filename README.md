# CSV → JSON → Parquet ETL Pipeline

This project demonstrates a simple Python ETL pipeline that:

- Reads a CSV file
- Cleans and transforms the data
- Outputs newline-delimited JSON (ndjson)
- Outputs a Parquet file for analytics

## Requirements

- Python 3.10+
- pandas
- pyarrow (or fastparquet)
- numpy

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Run the ETL pipeline (example):

```bash
python etl/etl.py --input input.csv --output-dir outputs
```

The pipeline will produce newline-delimited JSON and a Parquet file in the `outputs/` directory (by default `outputs/output.json` and `outputs/output.parquet`).

## Verify Parquet output

You can inspect the generated Parquet file with a short Python snippet:

```python
import pandas as pd

# Load the Parquet file
df = pd.read_parquet("outputs/output.parquet")

# Show first few rows
print(df.head())

# Show info and summary
df.info()

# Count rows per age category (example)
print(df["age_category"].value_counts())
```

What to check

- Data was cleaned correctly (no unexpected nulls, types are correct)
- `age_category` (or other derived fields) were computed as expected
- JSON & Parquet outputs contain the expected columns and row counts

## Project structure

```
csv-json-parquet-etl/
├─ etl/
│  └─ etl.py              # Main ETL pipeline
├─ verify_parquet.py       # Script to verify Parquet output
├─ input.csv               # Sample CSV input
├─ outputs/                # Generated JSON & Parquet files
├─ requirements.txt        # Dependencies
├─ README.md               # This file
└─ .gitignore              # Ignore venv, outputs, __pycache__
```

## Notes

- Use the VS Code debugger or print statements to inspect intermediate results while developing.
- Make sure `pyarrow` or `fastparquet` is installed to write/read Parquet files.
- For very large CSV files, consider using the `chunksize=` argument in `pandas.read_csv` to process them in batches.