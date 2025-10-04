import pandas as pd

# Read Parquet file
df = pd.read_parquet("outputs/output.parquet")

# Show the first few rows
print("First 5 rows of the Parquet file:")
print(df.head())

# Show info and summary statistics
print("\nDataFrame Info:")
df.info()

print("\nAge category counts:")
print(df["age_category"].value_counts())