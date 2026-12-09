###  Login Utils 
###Ismam Bin Hasnat
### 06 11 2026

import os
from pathlib import Path
from dotenv import load_dotenv

# .env lives in the project root, one level above Src
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

ENTSOE_API_TOKEN = os.getenv("ENTSOE_API_TOKEN")
if not ENTSOE_API_TOKEN:
    raise ValueError(
        "ENTSOE_API_TOKEN environment variable is not set."
    )