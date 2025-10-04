"""
etl/etl.py
CSV -> JSON (ndjson) -> Parquet ETL with basic cleaning and logging.

"""

from pathlib import Path
import argparse
import logging
import pandas as pd
from typing import Tuple
import numpy as np

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler("etl.log"),
            logging.StreamHandler()
        ]
    )

def parse_args()->argparse.Namespace:
    p = argparse.ArgumentParser(description="ETL Pipeline: CSV -> JSON (ndjson) -> Parquet")
    p.add_argument("--input", "-i", required=True, help="Input CSV file path")
    p.add_argument("--output-dir", "-o", default="outputs", help="Output directory")
    p.add_argument("--dropna", action="store_true", help="Drop rows with any missing values")
    return p.parse_args()

def transform_dataframe(df:pd.DataFrame, dropna:bool=False)->pd.DataFrame:
    """
    Clean & transform the DataFrame:
    - Ensure 'age' is numeric
    - Drop rows with missing required fields (name, age, city) or all NA if dropna=True
    - Add 'age_category'
    """
    df = df.copy()
    # Normalize column names
    df.columns=df.columns.str.strip()

    #  Coerse the 'age' to numeric, forcing errors to NaN
    if 'age' in df.columns:
        df['age'] = pd.to_numeric(df['age'], errors='coerce')

    # Drop rows with missing required fields
    
    if dropna:
        df = df.dropna(how='all')
    else:
        required_fields = ['name', 'age', 'city']
        df = df.dropna(subset=required_fields)
    
    # Add age_category

    conditions = [
    (df['age'] <= 12),
    (df['age'] > 12) & (df['age'] <= 18),
    (df['age'] > 18) & (df['age'] <= 64),
    (df['age'] > 64)]
    choices = ['Child', 'Teen', 'Adult', 'Senior']

    # Use np.select() to apply the conditions
    df['age_category'] = np.select(conditions, choices, default='Unknown')

    return df

def run_etl(input_path:Path, output_dir:Path, dropna:bool) -> Tuple[Path, Path]:
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    logging.info("Reading CSV: %s", input_path)
    df = pd.read_csv(input_path)
    logging.info("Raw rows: %d, columns: %d", len(df), df.shape[1])

    df_clean = transform_dataframe(df, dropna=dropna)
    logging.info("After cleaning rows: %d", len(df_clean))

    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "output.json"         # newline-delimited JSON
    parquet_path = output_dir / "output.parquet"

    logging.info("Writing JSON (ndjson) -> %s", json_path)
    df_clean.to_json(json_path, orient="records", lines=True, force_ascii=False)

    logging.info("Writing Parquet -> %s", parquet_path)
    try:
        df_clean.to_parquet(parquet_path, index=False)  # engine inferred (pyarrow/fastparquet)
    except Exception as e:
        logging.error("Failed to write Parquet: %s", e)
        logging.info("Make sure a parquet engine (pyarrow or fastparquet) is installed: pip install pyarrow")
        raise

    return json_path, parquet_path

def main():
    setup_logging()
    args = parse_args()
    input_path = Path(args.input)
    out_dir = Path(args.output_dir)
    try:
        json_path, parquet_path = run_etl(input_path, out_dir, dropna=args.dropna)
        logging.info("ETL completed. JSON: %s, Parquet: %s", json_path, parquet_path)
    except Exception as exc:
        logging.error("ETL failed: %s", exc)
        raise SystemExit(1)


if __name__ == "__main__":
    main()