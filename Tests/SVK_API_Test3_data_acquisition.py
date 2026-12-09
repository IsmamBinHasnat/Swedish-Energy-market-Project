### SVK API test 2, Fetching the day-ahead prices for the last 5 years for ML application
### Ismam Bin Hasnat
### 16-11- 2026

from ckanapi import RemoteCKAN
import pandas as pd
from sympy import false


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


### Exporting all datasets to one Excel file, one sheet per dataset - works for small datasets. Large datasets should use CSV or Parquet for efficiency..
output_file = "svk_market_data_compiled"
svk_datasets = {
    "Day_Ahead_Price": df_dayAhead,
    "Physical_Power_Flow": df_physical_power_flow,
    "aFRR_Capacity": df_afrr_capacity_market,
    "mFRR_Capacity": df_mfRR_capacity_market,
}

## For when to write a dataset into an excel file. For large datasets, csv or parquet might be more efficient.
# with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
#     for sheet_name, df in sheets.items():
#         df.to_excel(writer, sheet_name=sheet_name, index=False)for sheet_name, df in sheets.items():
  

for data_sets, df in svk_datasets.items():
    df.to_csv(f"svk_{data_sets}.csv", index=False)
    print(f"Saved {data_sets}: {df.shape}")

print(f"Saved {len(svk_datasets)} CSV files")




