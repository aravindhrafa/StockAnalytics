
from groww_connection import groww

quote = groww.get_quote(
    exchange=groww.EXCHANGE_NSE,
    segment=groww.SEGMENT_CASH,
    trading_symbol="RELIANCE"
)

ohlc = quote.get("ohlc", {})

print("\n===== RELIANCE MARKET DATA =====")
print("Last Price:", quote.get("last_price"))
print("Volume:", quote.get("volume"))
print("Open:", ohlc.get("open"))
print("High:", ohlc.get("high"))
print("Low:", ohlc.get("low"))
print("Previous Close:", ohlc.get("close"))
print("Day Change %:", quote.get("day_change_perc"))
