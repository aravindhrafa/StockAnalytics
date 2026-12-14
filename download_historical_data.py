
import os
import time
import pandas as pd

from datetime import date, timedelta
from groww_connection import groww


# =====================================================
# CONFIGURATION
# =====================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SYMBOL = "NSE-RELIANCE"

OUTPUT_FILE = os.path.join(
    BASE_DIR,
    "reliance_20day_history.csv"
)

LOOKBACK_DAYS = 45

START_DATE = date.today() - timedelta(days=LOOKBACK_DAYS)
END_DATE = date.today()

CANDLE_COLUMNS_6 = [
    "timestamp",
    "open",
    "high",
    "low",
    "close",
    "volume"
]

CANDLE_COLUMNS_7 = [
    "timestamp",
    "open",
    "high",
    "low",
    "close",
    "volume",
    "open_interest"
]


# =====================================================
# FUNCTION: NORMALIZE CANDLE DATA
# =====================================================

def normalize_candles(candles):

    if not candles:
        return pd.DataFrame()

    # Identify candle structure
    lengths = set(len(candle) for candle in candles)

    if lengths == {6}:
        columns = CANDLE_COLUMNS_6

    elif lengths == {7}:
        columns = CANDLE_COLUMNS_7

    else:
        raise ValueError(
            f"Inconsistent candle structures: {lengths}"
        )

    df = pd.DataFrame(
        candles,
        columns=columns
    )

    # Convert timestamp
    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        errors="coerce"
    )

    # Convert numeric columns
    numeric_columns = [
        "open",
        "high",
        "low",
        "close",
        "volume"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # Remove invalid records
    df = df.dropna(
        subset=["timestamp", "volume"]
    )

    return df


# =====================================================
# FUNCTION: DOWNLOAD ONE TRADING DATE
# =====================================================

def download_one_day(trading_date):

    try:

        print(f"\nDownloading: {trading_date}")

        response = groww.get_historical_candles(
            exchange=groww.EXCHANGE_NSE,
            segment=groww.SEGMENT_CASH,
            groww_symbol=SYMBOL,
            start_time=f"{trading_date} 09:15:00",
            end_time=f"{trading_date} 15:30:00",
            candle_interval=groww.CANDLE_INTERVAL_MIN_1
        )

        candles = response.get("candles", [])

        if not candles:
            print("No candles returned.")
            return pd.DataFrame()

        print("Candles received:", len(candles))
        print("Candle field count:", len(candles[0]))

        return normalize_candles(candles)

    except Exception as error:

        print(
            "Download failed:",
            type(error).__name__,
            str(error)
        )

        return pd.DataFrame()


# =====================================================
# MAIN DOWNLOAD PROCESS
# =====================================================

def main():

    print("=" * 55)
    print("GROWW HISTORICAL DATA DOWNLOADER")
    print("=" * 55)

    all_data = []

    current_date = START_DATE

    while current_date <= END_DATE:

        # Skip weekends
        if current_date.weekday() < 5:

            daily_data = download_one_day(
                current_date
            )

            if not daily_data.empty:

                all_data.append(daily_data)

        current_date += timedelta(days=1)

        # Avoid rapid repeated requests
        time.sleep(0.5)

    # =================================================
    # COMBINE ALL TRADING SESSIONS
    # =================================================

    if not all_data:

        print("\nNo historical data downloaded.")
        return

    df = pd.concat(
        all_data,
        ignore_index=True
    )

    # Remove duplicates
    df = df.drop_duplicates(
        subset=["timestamp"]
    )

    # Sort chronologically
    df = df.sort_values(
        "timestamp"
    ).reset_index(drop=True)

    # Extract trading date
    df["trading_date"] = (
        df["timestamp"].dt.date
    )

    # Extract minute of trading session
    df["time"] = (
        df["timestamp"].dt.strftime("%H:%M")
    )

    # =================================================
    # DATA QUALITY CHECKS
    # =================================================

    total_candles = len(df)

    total_sessions = (
        df["trading_date"].nunique()
    )

    print("\n" + "=" * 55)
    print("HISTORICAL DOWNLOAD SUMMARY")
    print("=" * 55)

    print("Stock:", SYMBOL)
    print("Total candles:", total_candles)
    print("Trading sessions:", total_sessions)

    print("\nAvailable sessions:")

    print(
        df.groupby("trading_date")
        .size()
        .to_string()
    )

    print("\nFirst five records:")

    print(
        df.head().to_string(index=False)
    )

    # =================================================
    # SAVE CSV
    # =================================================

    df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print("\nHistorical data saved successfully!")
    print("File:", OUTPUT_FILE)

    print("\nVolume summary:")

    print(
        df["volume"].describe()
    )

    if total_sessions < 20:

        print(
            "\nWARNING: Fewer than 20 trading sessions "
            "were retrieved."
        )

    else:

        print(
            "\nSUCCESS: At least 20 trading sessions "
            "are available."
        )


# =====================================================
# EXECUTION
# =====================================================

if __name__ == "__main__":
    main()
