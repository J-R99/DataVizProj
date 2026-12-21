# Time in the Market vs. Timing the Market (2004–2024)

**Team:** Joshua Rojas

**One-Sentence Insight:** Over the 20-year period from 2004 to 2024, an active Panic Buyer who hoards biweekly $250 contributions in a 4% cash reserve and deploys them only during CBOE VIX spikes (VIX >= 25, 35, 45) experiences dramatic crash-era rebounds yet ultimately converges to nearly the exact same terminal wealth as a Blind DCA investor buying $250 of the S&P 500 every two weeks.

## Links
- **Published Observable Notebook:** [https://observablehq.com/@jr99/untitled/2]
- **Project Report:** [REPORT.md](REPORT.md)

## Reproducing the Data & Static Charts
1. Download the two public-domain Kaggle datasets and place them in `data/raw/` as `sp500.csv` and `vix-daily.csv`:
   - [VIX - CBOE Volatility Index](https://www.kaggle.com/datasets/joebeachcapital/vix-cboe-volatility-index)
   - [S&P 500 Historical Data](https://www.kaggle.com/datasets/henryhan117/sp-500-historical-data)
2. Install dependencies and run the ETL script:
   ```bash
   pip install -r requirements.txt
   python scripts/prepare_data.py