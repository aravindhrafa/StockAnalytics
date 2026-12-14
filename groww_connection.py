
import os
from pathlib import Path
from dotenv import load_dotenv
from growwapi import GrowwAPI

# Locate .env in the project directory
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

ACCESS_TOKEN = os.getenv("GROWW_ACCESS_TOKEN")

if not ACCESS_TOKEN:
    raise ValueError("Groww access token missing!")

groww = GrowwAPI(ACCESS_TOKEN)

print("Groww client initialized successfully!")
