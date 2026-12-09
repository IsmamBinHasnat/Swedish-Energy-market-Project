###  Configure
###Ismam Bin Hasnat
### 06 11 2026


# import requests
# import pandas as pd

# url = "https://web-api.tp.entsoe.eu/api?documentType=A44&out_Domain=10YAT-APG------L&in_Domain=10YAT-APG------L&periodStart=202407272200&periodEnd=202407282200"

# payload={"documentType": "A44", "out_Domain": "10YAT-APG------L", "in_Domain": "10YAT-APG------L", "periodStart": "202407272200", "periodEnd": "202607282200"}
# headers = {"Content-Type": "application/x-www-form-urlencoded"}

# response = requests.request("GET", url, headers=headers, data=payload)
# df = pd.DataFrame([x.split(',') for x in response.text.split('\n')])

# print(response.text)
# print(df)



###
# src/download_prices.py

from pathlib import Path
from datetime import datetime, timezone
import pandas as pd
import requests

from config import ENTSOE_API_TOKEN


PROJECT_ROOT = Path(__file__).resolve().parent.parent


RAW_DIR = PROJECT_ROOT / "Data" / "raw" / "TP_SE1_ENERGY_PRICES_2026"
RAW_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = PROJECT_ROOT / "Data" / "raw" / "retrieval_log.csv"


# SE1 EIC code
SE1 = "10Y1001A1001A44P"


def log_request(
    source,
    start_date,
    end_date,
    status,
    filename
):
    row = pd.DataFrame(
        [{
            "request_time": datetime.now(timezone.utc),
            "source": source,
            "start_date": start_date,
            "end_date": end_date,
            "status": status,
            "file_saved": filename
        }]
    )

    if LOG_FILE.exists():
        row.to_csv(
            LOG_FILE,
            mode="a",
            header=False,
            index=False
        )
    else:
        row.to_csv(LOG_FILE, index=False)


def download_sample():

    start = "202401010000"
    end = "202401030000"

    params = {
        "securityToken": ENTSOE_API_TOKEN,
        "documentType": "A44",
        "in_Domain": SE1,
        "out_Domain": SE1,
        "periodStart": start,
        "periodEnd": end
    }

    url = "https://web-api.tp.entsoe.eu/api"

    response = requests.get(
        url,
        params=params,
        timeout=120
    )

    file_name = (
        RAW_DIR /
        f"prices_SE1_{start}_{end}.xml"
    )

    if response.status_code == 200:

        file_name.write_text(
            response.text,
            encoding="utf-8"
        )

        log_request(
            source="ENTSO-E",
            start_date=start,
            end_date=end,
            status="SUCCESS",
            filename=file_name.name
        )

        print(f"Saved: {file_name}")

    else:

        log_request(
            source="ENTSO-E",
            start_date=start,
            end_date=end,
            status=f"ERROR_{response.status_code}",
            filename=""
        )

        print(response.text)
        response.raise_for_status()


if __name__ == "__main__":
    download_sample()
