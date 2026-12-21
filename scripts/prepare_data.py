import pandas as pd
import numpy as np
from pathlib import Path

RAW_DIR = Path("data/raw")
OUT_PATH = Path("data/processed/merged_portfolios.csv")
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)

# 1. Load & standardize Kaggle datasets
spx = pd.read_csv(RAW_DIR / "sp500.csv")
vix = pd.read_csv(RAW_DIR / "vix-daily.csv")

# Normalize column names across common Kaggle variants
spx.columns = [c.strip().lower() for c in spx.columns]
vix.columns = [c.strip().lower() for c in vix.columns]

spx_date_col = "date"
spx_close_col = "close" if "close" in spx.columns else "adj close"
vix_date_col = "date"
vix_close_col = "vix close" if "vix close" in vix.columns else "close"

spx = spx[[spx_date_col, spx_close_col]].rename(
    columns={spx_date_col: "Date", spx_close_col: "SPX"}
)
vix = vix[[vix_date_col, vix_close_col]].rename(
    columns={vix_date_col: "Date", vix_close_col: "VIX"}
)

spx["Date"] = pd.to_datetime(spx["Date"])
vix["Date"] = pd.to_datetime(vix["Date"])

# 2. Inner merge & filter to 2004–2024
df = (
    pd.merge(spx, vix, on="Date", how="inner")
    .dropna()
    .sort_values("Date")
    .query("'2004-01-01' <= Date <= '2024-12-31'")
    .reset_index(drop=True)
)

# 3. Simulate Blind DCA vs. Panic Buyer (daily accrual, biweekly contributions)
INITIAL_CAPITAL = 10000.0
BIWEEKLY_CONTRIB = 250.0
DAILY_CASH_RATE = (1 + 0.04) ** (1 / 252) - 1

dca_shares = INITIAL_CAPITAL / df.loc[0, "SPX"]
panic_shares = INITIAL_CAPITAL / df.loc[0, "SPX"]
panic_cash = 0.0
running_peak = df.loc[0, "SPX"]

records = []
for i, row in df.iterrows():
    price = float(row["SPX"])
    v = float(row["VIX"])
    running_peak = max(running_peak, price)
    drawdown_pct = ((price - running_peak) / running_peak) * 100.0

    # Biweekly contribution every 10 trading days
    if i > 0 and i % 10 == 0:
        dca_shares += BIWEEKLY_CONTRIB / price
        panic_cash += BIWEEKLY_CONTRIB

    # Accrue 4% APY on uninvested cash reserve
    panic_cash *= 1 + DAILY_CASH_RATE

    # Tiered VIX deployment
    deploy_frac = 1.0 if v >= 45 else (0.50 if v >= 35 else (0.10 if v >= 25 else 0.0))
    deployed = panic_cash * deploy_frac
    if deployed > 0:
        panic_shares += deployed / price
        panic_cash -= deployed

    dca_val = dca_shares * price
    panic_val = panic_shares * price + panic_cash

    records.append({
        "Date": row["Date"].strftime("%Y-%m-%d"),
        "SPX": round(price, 2),
        "VIX": round(v, 2),
        "Drawdown_Pct": round(drawdown_pct, 2),
        "DCA_Value": round(dca_val, 2),
        "Panic_Value": round(panic_val, 2),
        "Panic_Cash": round(panic_cash, 2),
        "Wealth_Gap": round(dca_val - panic_val, 2),
        "Deployed_Flag": 1 if deployed > 0 else 0,
    })

full_df = pd.DataFrame(records)

# 4. Step every 10 trading days (~500 frames) and always include the final row
stepped_df = full_df.iloc[::10].copy()
if stepped_df.iloc[-1]["Date"] != full_df.iloc[-1]["Date"]:
    stepped_df = pd.concat([stepped_df, full_df.iloc[[-1]]], ignore_index=True)

stepped_df.to_csv(OUT_PATH, index=False)
print(f"Saved {len(stepped_df)} frames to {OUT_PATH}")
print(stepped_df.tail(3))