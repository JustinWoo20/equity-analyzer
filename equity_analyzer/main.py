import csv
from datetime import date
from pathlib import Path
from src.config import SCREENER_RESULTS, PEER_BENCHMARKS
from src import analyze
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

conn = sql.connect(PEER_BENCHMARKS / f"peer_benchmark_{year}_{month}.db")
cur = conn.cursor()

# Choose whether to input an individual stock or retrieve a group from a csv file
analyze_type = input('Would you like to analyze an individual stock or a group of stocks? \n'
                     'Please enter either "stock" or "group": ')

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

analyze.analyze_stocks(stock_list=target_list)

conn.close()