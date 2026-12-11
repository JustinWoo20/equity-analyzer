# 📈 Equity Analyzer

A python based research tool that calculates various financial metrics and provides technical indicator guidance. Both yearly
and quarterly data is used to provide multiple viewpoints of a company's financial health. There are two options to 
either upload a csv file with the target companies, or enter your choice of a single stock.

- **Fundamental Metric Plots**
  - Net Income
  - Shareholder Equity
  - Operating Cash Flow and Free Cash Flow
  - Return on Invested Capital
  - Free Cash Flow Margin
  - Operating Income Growth 
  - Operating Margin + Trend 
  - Gross Margin<br>
- **Plots the following technical indicators**
  - 3 Year Price chart
  - RSI (Relative Strength Index)
  - Price with RSI overlay
  - MACD (Moving Average Convergence/Divergence)
  - Price with MACD Indicators
  - Stochastic Oscillator
  - Price with Stochastic overlay

---

## 📂 File Structure
```
equity-analyzer
├── equity_analyzer/
│   ├── src/ # Source scripts for screening and analysis
│   │    ├── __init__.py
│   │    ├── config.py # File paths for connecting to data directory
│   │    ├── earnings.py # Collect earnings data and create earnings plots
│   │    ├── financial_metrics.py # Calculate financial metrics and create plots
│   │    ├── get_financials.py # Obtain financial statemeents
│   │    └── technical_indicators.py # Plot technical indicators    
│   ├── __init__.py
│   ├── config.py # Paths for saving benchmark data
│   └── main.py # Main script for calculating benchmarks
├── ex_images/ # Stores example images for README
├── environment.yml # Required packages for installing via conda
├── README.md # Current file
└── requirements.txt # Required packages for installing via pip
```

---

## 🚧 Setup Instructions

1. **Clone the repo and enter it**
```bash
   git clone https://github.com/JustinWoo20/equity-analyzer.git
   cd equity-analyzer
```

2. **Create the environment and install dependencies** (choose one)

   **Option A: Conda**
```bash
   conda env create -f environment.yml
   conda activate equity-analyzer
```

   **Option B: venv + pip**
```bash
   python -m venv .venv
   source .venv/bin/activate      # macOS/Linux
   .\.venv\Scripts\activate       # Windows
   pip install -r requirements.txt
```

3. **Run**
```bash
   python -m equity_analyzer.main
```
   Choose a single stock or group when prompted.

---

## 📷 Example Outputs
![FICO_RSI](ex_images/FICO_RSI.png)

![WIX_netIncome](ex_images/WIX_netIncome.png)

---
## 📌 Future Improvements
- Add additional metrics

---

### 📜 License
MIT License – free to use, modify, and distribute.

---
### ⚠️ Disclaimer
This is a portfolio project and is not licensed financial advice.
Always perform independent research and consult a licensed financial professional before 
making any investment decisions.