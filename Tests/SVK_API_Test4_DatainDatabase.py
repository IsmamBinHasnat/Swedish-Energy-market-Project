### SVK API test 2, Fetching the day-ahead prices for the last 5 years for ML application
### Ismam Bin Hasnat
### 16-11- 2026

from ckanapi import RemoteCKAN
import duckdb
import pandas as pd


### Fetching the day-ahead prices from SVK API
ck = RemoteCKAN('https://data.svk.se/')


def fetch_all(resource_id, page_size=10000):
    """datastore_search returns only 100 rows by default, so page through all records."""
    records, offset = [], 0
    while True:
        result = ck.action.datastore_search(
            resource_id=resource_id, limit=page_size, offset=offset)
        batch = result['records']
        records.extend(batch)
        offset += len(batch)
        if not batch or offset >= result.get('total', offset):
            break
    return pd.DataFrame(records)


df_dayAhead = fetch_all("cf392ef3-7345-4e98-970e-83088c185570")
print((df_dayAhead.shape))
print(df_dayAhead.head())
print(df_dayAhead.columns.tolist())


## Fetching the Physical Market from SVK API
df_physical_power_flow = fetch_all("4aa94b88-9f42-4f0a-a6a8-8e47aadc782a")
print("Physical power flow market sharpe: " +str(df_physical_power_flow.shape))
print(df_physical_power_flow.head())
print(df_physical_power_flow.columns.tolist())


### Fetching aFRR Capacity Market
df_afrr_capacity_market = fetch_all("6351d2cc-1657-43eb-b112-b8408c700529")
print("aFRR capacity market sharpe: " +str(df_afrr_capacity_market.shape))
print(df_afrr_capacity_market.head())
print(df_afrr_capacity_market.columns.tolist())

### Fetching mFRR Capacity Market
df_mfRR_capacity_market = fetch_all("0c56e30d-8fce-4c27-afc8-621c230ae34d")
print("mFRR capacity market sharpe: " +str(df_mfRR_capacity_market.shape))
print(df_mfRR_capacity_market.head())
print(df_mfRR_capacity_market.columns.tolist())


### Storing all datasets in one DuckDB database, one table per dataset (Excel's row limit is too small for these datasets)
db_file = "svk_market_data.duckdb"
sheets = {
    "Day_Ahead_Price": df_dayAhead,
    "Physical_Power_Flow": df_physical_power_flow,
    "aFRR_Capacity": df_afrr_capacity_market,
    "mFRR_Capacity": df_mfRR_capacity_market,
}

## For when to write a dataset into an excel file. For large datasets, csv or parquet might be more efficient.
# with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
#     for sheet_name, df in sheets.items():
#         df.to_excel(writer, sheet_name=sheet_name, index=False)for sheet_name, df in sheets.items():
  

## Connecting to DuckDB and storing datasets as tables
con = duckdb.connect(db_file)
for sheet_name, df in sheets.items():
    table = sheet_name.lower()
    con.register("staging_df", df)
    con.execute(f"CREATE OR REPLACE TABLE {table} AS SELECT * FROM staging_df")
    con.unregister("staging_df")
    row_count = con.execute(f"SELECT COUNT(*) FROM {table}").fetchall()[0][0]
    print(f"Saved {sheet_name} to table '{table}': {row_count} rows")
con.close()

print(f"Saved {len(sheets)} tables to {db_file}")




