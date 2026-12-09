# %% [markdown]
# Nord Pool Day-Ahead Prices - public Market Data API (no login needed)
# Source: https://apis.io/providers/nordpool/ lists "Nord Pool Day-Ahead Prices API"
# as a public, freemium REST API. The listing gives no URL, so the endpoint below
# is the Nord Pool Data Portal API, which must be checked against its Swagger docs.

# %% Block 1 - Imports                                  # Power BI: partly - needs requests + pandas in the Python env Power BI uses; no pathlib needed
import requests                      # HTTP library used to call the REST API
import pandas as pd                  # Table library used to reshape the JSON response
from pathlib import Path             # Cross-platform file path handling
from datetime import date, timedelta # Date objects for the requested delivery day

# %% Block 2 - Configuration                             # Power BI: partly - reuse it, but drop OUTPUT_DIR (__file__ does not exist in Power BI scripts)
BASE_URL = "https://dataportal-api.nordpoolgroup.com/api"  # Root address of the Nord Pool Data Portal API
ENDPOINT = f"{BASE_URL}/DayAheadPrices"                    # Path that returns day-ahead auction prices
DELIVERY_AREAS = ["SE1", "SE2", "SE3", "SE4"]              # Swedish bidding zones to request
CURRENCY = "SEK"                                           # Price currency (EUR, SEK, NOK, DKK also exist)
MARKET = "DayAhead"                                        # Market type; day-ahead auction prices
TIMEOUT_SECONDS = 30                                       # Give up if the server does not reply in time
OUTPUT_DIR = Path(__file__).resolve().parent.parent / "Data" / "processed"  # Project Data/Raw folder (parent of Tests/)
HEADERS = {"Accept": "application/json"}                   # Ask the server to reply with JSON
LOCAL_TZ = "Europe/Stockholm"                              # API times are UTC; the delivery day runs 00:00-24:00 in this zone

# %% Block 3 - Function that downloads one day of prices  # Power BI: yes - works unchanged inside a Power BI Python script
def fetch_day_ahead(delivery_date: date) -> dict:
    """Return the raw JSON dict of day-ahead prices for one delivery date."""
    params = {
        "date": delivery_date.isoformat(),       # Delivery day formatted as YYYY-MM-DD
        "market": MARKET,                        # Market type chosen in configuration
        "deliveryArea": ",".join(DELIVERY_AREAS),  # Comma-separated list of bidding zones
        "currency": CURRENCY,                    # Currency chosen in configuration
    }
    response = requests.get(ENDPOINT, params=params, headers=HEADERS, timeout=TIMEOUT_SECONDS)  # Send GET request
    if response.status_code == 204:              # 204 = no content, prices are not published yet
        raise ValueError(f"No prices published yet for {delivery_date}")  # Stop with a clear message
    response.raise_for_status()                  # Raise an error for any other 4xx/5xx status
    return response.json()                       # Convert the JSON body into a Python dict

# %% Block 4 - Function that turns the JSON into a flat table  # Power BI: partly - timezone-aware columns are not supported, see Block 9
def to_dataframe(payload: dict) -> pd.DataFrame:
    """Flatten the 'multiAreaEntries' list into one row per time slot and area."""
    rows = []                                                # Collector for the flat rows
    for entry in payload["multiAreaEntries"]:                # Each entry is one delivery time slot
        for area, price in entry["entryPerArea"].items():    # Each slot holds one price per bidding zone
            rows.append({
                "delivery_start": entry["deliveryStart"],    # Slot start time as sent by the API (UTC, ISO 8601)
                "delivery_end": entry["deliveryEnd"],        # Slot end time as sent by the API (UTC, ISO 8601)
                "area": area,                                # Bidding zone code, e.g. SE3
                "price": price,                              # Price per MWh in the chosen currency
                "currency": payload["currency"],             # Currency echoed back by the API
            })
    df = pd.DataFrame(rows)                                  # Build the table from the list of dicts
    df["delivery_start"] = pd.to_datetime(df["delivery_start"], utc=True).dt.tz_convert(LOCAL_TZ)  # UTC -> Swedish time (handles DST)
    df["delivery_end"] = pd.to_datetime(df["delivery_end"], utc=True).dt.tz_convert(LOCAL_TZ)      # UTC -> Swedish time (handles DST)
    return df                                                # Hand the finished table back

# %% Block 5 - Run for tomorrow (day-ahead prices are usually published around 13:00 CET)  # Power BI: no - prints and single-day logic; use Block 9
target_date = date.today() + timedelta(days=1)  # Tomorrow's delivery date
try:
    raw = fetch_day_ahead(target_date)          # Download the JSON
except ValueError:
    target_date = date.today()                  # Fall back to today if tomorrow is not published yet
    raw = fetch_day_ahead(target_date)          # Download today's JSON instead

print("Delivery date :", raw.get("deliveryDateCET"))  # Delivery date in CET as reported by the API
print("Currency      :", raw.get("currency"))         # Currency of the prices
print("Area states   :", raw.get("areaStates"))       # Publication state per area

# %% Block 6 - Convert and preview                        # Power BI: no - console preview only; Power BI shows the table itself
prices = to_dataframe(raw)       # Flatten JSON to a table
print(prices.head(10))           # Show the first 10 rows
print(prices.groupby("area")["price"].agg(["min", "mean", "max"]))  # Quick min/mean/max check per zone

# %% Block 7 - Save to CSV in Data/Raw                    # Power BI: no - not needed; Power BI could instead import the saved CSV via Get Data > Text/CSV
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)                        # Create the folder if it is missing
out_file = OUTPUT_DIR / f"NORDPOOL_DAYAHEAD_3_{target_date:%Y%m%d}.csv"  # File name includes the delivery date
prices.to_csv(out_file, index=False)                                 # Write the table without the row index
print("Saved:", out_file)                                            # Confirm where the file went

# %% Block 8 - Optional: download a date range (one request per day)  # Power BI: yes - the logic is reused in Block 9
def fetch_range(start: date, end: date) -> pd.DataFrame:
    """Download and combine day-ahead prices for every day from start to end inclusive."""
    frames = []                                    # Collector for the daily tables
    current = start                                # Day currently being requested
    while current <= end:                          # Loop until the last day is done
        try:
            frames.append(to_dataframe(fetch_day_ahead(current)))  # Download and flatten one day
        except (ValueError, requests.HTTPError) as err:            # Skip days that are missing or fail
            print(f"Skipped {current}: {err}")                     # Tell the user which day was skipped
        current += timedelta(days=1)               # Move on to the next day
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()  # Merge all days into one table

# Uncomment to download a week of history:
# history = fetch_range(date(2025, 9, 1), date(2025, 9, 7))
# history.to_csv(OUTPUT_DIR / "NORDPOOL_DAYAHEAD_20250901_20250907.csv", index=False)

# %% Block 9 - Power BI ready script (Get Data > Python script, paste only this block)  # Power BI: yes - self-contained
import requests                                   # HTTP library (must be installed in the Python env set in Power BI options)
import pandas as pd                               # Power BI reads every top-level DataFrame as a table
from datetime import date, timedelta              # Date arithmetic for the request window

pbi_url = "https://dataportal-api.nordpoolgroup.com/api/DayAheadPrices"  # Same public endpoint as Block 2
pbi_areas = "SE1,SE2,SE3,SE4"                     # Swedish bidding zones
pbi_days_back = 7                                 # How many past days to load on each refresh
pbi_start = date.today() - timedelta(days=pbi_days_back)  # First delivery day to request
pbi_end = date.today() + timedelta(days=1)        # Tomorrow; skipped automatically if not yet published

pbi_frames = []                                   # Collector for the daily tables
pbi_day = pbi_start                               # Day currently being requested
while pbi_day <= pbi_end:                         # Loop over every day in the window
    pbi_resp = requests.get(                      # Send one GET request per delivery day
        pbi_url,
        params={"date": pbi_day.isoformat(), "market": "DayAhead", "deliveryArea": pbi_areas, "currency": "SEK"},  # Query string
        headers={"Accept": "application/json"},   # Ask for JSON
        timeout=30,                               # Do not hang the refresh
    )
    if pbi_resp.status_code == 200:               # Only parse days that returned data (204 = not published yet)
        for pbi_entry in pbi_resp.json()["multiAreaEntries"]:             # One entry per time slot
            for pbi_area, pbi_price in pbi_entry["entryPerArea"].items():  # One price per zone
                pbi_frames.append({
                    "delivery_start": pbi_entry["deliveryStart"],  # Slot start (UTC text)
                    "delivery_end": pbi_entry["deliveryEnd"],      # Slot end (UTC text)
                    "area": pbi_area,                              # Bidding zone code
                    "price_sek_per_mwh": pbi_price,                # Price per MWh in SEK
                })
    pbi_day += timedelta(days=1)                  # Next delivery day

nordpool_prices = pd.DataFrame(pbi_frames)        # Final table; Power BI lists it in the Navigator by this name
for pbi_col in ["delivery_start", "delivery_end"]:  # Convert both time columns
    nordpool_prices[pbi_col] = (
        pd.to_datetime(nordpool_prices[pbi_col], utc=True)  # Parse as UTC
        .dt.tz_convert("Europe/Stockholm")                  # Convert to Swedish local time (00:00-24:00 delivery day)
        .dt.tz_localize(None)                               # Drop the timezone: Power BI Python cannot import tz-aware columns
    )

# %% Block 10 - Better alternative: Power Query M (Get Data > Blank Query > Advanced Editor)  # Power BI: yes - recommended, no Python needed
# Paste the M code below. It uses Power BI's built-in web connector, so it refreshes in the
# Power BI Service with no gateway and no Python install (Python scripts need a personal gateway).
#
# let
#     Today     = Date.From(DateTime.LocalNow()),                                   // Current local date
#     Dates     = List.Dates(Date.AddDays(Today, -7), 9, #duration(1, 0, 0, 0)),    // 7 days back through tomorrow
#     GetDay    = (d as date) as list =>                                            // Function: one request per day
#         let
#             Resp = Web.Contents("https://dataportal-api.nordpoolgroup.com", [  // Base URL only, so the Service accepts it as static
#                 RelativePath = "api/DayAheadPrices",                              // Endpoint path
#                 Query = [date = Date.ToText(d, "yyyy-MM-dd"), market = "DayAhead",
#                          deliveryArea = "SE1,SE2,SE3,SE4", currency = "SEK"],     // Query string parameters
#                 ManualStatusHandling = {204, 400}                                 // Do not fail on unpublished days
#             ]),
#             Status = Value.Metadata(Resp)[Response.Status],                       // HTTP status code
#             Rows   = if Status = 200 then Json.Document(Resp)[multiAreaEntries] else {}  // Empty list if no data
#         in Rows,
#     Entries   = List.Combine(List.Transform(Dates, GetDay)),                      // Merge all days into one list
#     AsTable   = Table.FromRecords(Entries),                                       // List of records -> table
#     Expanded  = Table.ExpandRecordColumn(AsTable, "entryPerArea", {"SE1", "SE2", "SE3", "SE4"}),  // One column per zone
#     Unpivot   = Table.UnpivotOtherColumns(Expanded, {"deliveryStart", "deliveryEnd"}, "area", "price"),  // One row per zone
#     Typed     = Table.TransformColumns(Unpivot, {
#                     {"deliveryStart", each DateTimeZone.RemoveZone(DateTimeZone.SwitchZone(DateTimeZone.From(_), 0)), type datetime},  // UTC datetime (convert to Swedish time with a DAX/Power Query step)
#                     {"deliveryEnd",   each DateTimeZone.RemoveZone(DateTimeZone.SwitchZone(DateTimeZone.From(_), 0)), type datetime},
#                     {"price", each _, type number}                                // Price as a number
#                 })
# in
#     Typed
