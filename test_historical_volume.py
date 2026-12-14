
from groww_connection import groww
import pandas as pd

try:
    response = groww.get_historical_candles(
        exchange=groww.EXCHANGE_NSE,
        segment=groww.SEGMENT_CASH,
        groww_symbol="NSE-RELIANCE",
        start_time="2026-12-14 09:15:00",
        end_time="2026-12-14 15:30:00",
        candle_interval=groww.CANDLE_INTERVAL_MIN_1
    )

    candles = response.get("candles", [])

    print("Total candles retrieved:", len(candles))

    if candles:

        # Inspect actual API response
        print("\nFirst candle:")
        print(candles[0])

        # Six columns returned by Groww
        columns = [
            "timestamp",
            "open",
            "high",
            "low",
            "close",
            "volume"
        ]

        df = pd.DataFrame(candles, columns=columns)

        # Convert timestamp
        df["timestamp"] = pd.to_datetime(
            df["timestamp"])

        print("\n===== FIRST 10 CANDLES =====")
        print(df.head(10).to_string(index=False))

        print("\n===== VOLUME SUMMARY =====")
        print(df["volume"].describe())

        # Save historical data
        df.to_csv(
            "reliance_historical_volume.csv",
            index=False
        )

        print("\nCSV created successfully!")

    else:
        print("No historical candles returned.")

except Exception as e:
    print("ERROR:", type(e).__name__, str(e))
