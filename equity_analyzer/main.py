import csv
from datetime import date
from pathlib import Path
from src.config import SCREENER_RESULTS, PEER_BENCHMARKS
from src import get_financials, financial_metrics
import sqlite3 as sql

def choose_screener_file() -> Path:
    files = sorted(Path(SCREENER_RESULTS).glob('*.csv'))

    if not files:
        raise FileNotFoundError(f'No csv files found in {SCREENER_RESULTS}')

    print("Available csv files:")
    for idx, f in enumerate(files):
        print(f"{idx}: {f.stem}")

    target_group = input("Please choose a file by number: ").strip()
    if target_group.isdigit():
        return files[int(target_group)]

    else:
        raise TypeError("Please enter a valid number")

# Connect to peer group benchmarks
year = date.today().year
month = date.today().month

sql_conn = sql.connect(PEER_BENCHMARKS / f"peer_benchmarks_{year}_{month}.db")
sql_cur = sql_conn.cursor()

# Choose whether to input an individual stock or retrieve a group from a csv file
analyze_type = input('Would you like to analyze an individual stock or a group of stocks? \n'
                     'Please enter either "stock" or "group": ').lower().strip()

if analyze_type == 'stock':
    target_equity = input("Please input your target stock ticker: ").strip().upper()
    target_list = target_equity.split(',')

elif analyze_type == 'group':
    target_file = choose_screener_file()
    with open(target_file, 'r', newline='') as csvfile:
        reader = csv.DictReader(csvfile)
        target_list = [row['Symbol'] for row in reader]
    print(target_list)

# TODO: Go through and fix rename

for stock in target_list:
    print(f"Beginning analysis of {stock}")
    ticker = get_financials.get_ticker(stock)
    income_y, income_q, balance_y, balance_q, cashflow_y, cashflow_q = get_financials.financial_statements(ticker)

    # Check and report what's missing
    missing = []
    if income_y.empty:
        missing.append(f"Missing: {stock}'s income_y")
    if income_q.empty:
        missing.append(f"Missing: {stock}'s income_q")
    if balance_y.empty:
        missing.append(f"Missing: {stock}'s balance_y")
    if balance_q.empty:
        missing.append(f"Missing: {stock}'s balance_q")
    if cashflow_y.empty:
        missing.append(f"Missing: {stock}'s cashflow_y")
    if cashflow_q.empty:
        missing.append(f"Missing: {stock}'s cashflow_q")

    if missing:
        print(f"Skipping {stock}")
        continue

    # Obtain x-axis labels for charts
    years, quarters = get_financials.useful_variables(year_data=income_y, quarter_data=income_q)

    try:
        price_targets = financial_metrics.get_investor_confidence(ticker=ticker)

    except KeyError:
        print(f"Missing data for {stock}")
        print("Beginning analysis of next stock")
        continue


sql_conn.close()