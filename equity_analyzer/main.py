import csv
from datetime import date
from io import BytesIO
import matplotlib.figure as mplfig
from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
from src.config import SCREENER_RESULTS, PEER_BENCHMARKS, EQUITY_ANALYSIS_RESULTS
from src import get_financials, financial_metrics, earnings, technical_indicators
import sqlite3 as sql
# TODO: Debug 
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

# Connect to peer group benchmarks -------------------------------------------------------------------------------------
year = date.today().year
month = date.today().month

sql_conn = sql.connect(PEER_BENCHMARKS / f"peer_benchmarks_{year}_{month}.db")
sql_cur = sql_conn.cursor()

# Choose whether to input an individual stock or retrieve a group from a csv file --------------------------------------
analyze_type = input('Would you like to analyze an individual stock or a group of stocks? \n'
                     'Please enter either "stock" or "group": ').lower().strip()

if analyze_type == 'stock':
    file_stem = input("Please input your target stock ticker: ").strip().upper()
    target_list = file_stem.split(',')

elif analyze_type == 'group':
    target_file = choose_screener_file()
    file_stem = target_file.stem.split("_")[0]
    with open(target_file, 'r', newline='') as csvfile:
        reader = csv.DictReader(csvfile)
        target_list = [row['Symbol'] for row in reader]

else:
    raise SystemExit('Please input either "stock" or "group"')

# Create excel writer object -------------------------------------------------------------------------------------------
path = EQUITY_ANALYSIS_RESULTS / f"{file_stem}_{year}_{month}.xlsx"
with pd.ExcelWriter(path, engine='xlsxwriter') as writer:
# Analyze --------------------------------------------------------------------------------------------------------------
    for stock in target_list:
        figs = []
        # Obtain stock ticker object and financial statements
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
            price_targets, symbol = financial_metrics.get_investor_confidence(ticker=ticker, con=sql_conn)

        except KeyError:
            print(f"Missing data for {stock}")
            print("Beginning analysis of next stock")
            continue

        # Earnings
        df_eps, eps_bar = earnings.get_actual_hist_eps(ticker=ticker)
        figs.append(eps_bar)
        forward_eps_plot = earnings.get_hist_forward_eps(ticker=ticker, eps_previous=df_eps)
        figs.append(forward_eps_plot)
        quarter_plot, year_plot = earnings.get_eps_trends(ticker=ticker)
        figs.append(quarter_plot)
        figs.append(year_plot)

        # Net Income
        ni_year = financial_metrics.get_net_income_y(ticker=ticker, income=income_y, ticks=years)
        figs.append(ni_year)
        ni_quarter = financial_metrics.get_net_income_q(ticker=ticker, income=income_q, ticks=quarters)
        figs.append(ni_quarter)

        # Shareholder Equity
        se_year = financial_metrics.get_shareholder_equity(ticker=ticker, balance=balance_y, ticks=years)
        figs.append(se_year)
        se_quarter = financial_metrics.get_shareholder_equity_q(ticker=ticker, balance=balance_q, ticks=quarters)
        figs.append(se_quarter)

        # Cash Flow
        cash_flow_year = financial_metrics.get_cash_flow(ticker=ticker, cashflow=cashflow_y, ticks=years)
        figs.append(cash_flow_year)
        cash_flow_quarter = financial_metrics.get_cashflow_q(ticker=ticker, cashflow=cashflow_q, ticks=quarters)
        figs.append(cash_flow_quarter)

        # ROIC
        return_ic = financial_metrics.get_roic(ticker=ticker, income=income_y, balance=balance_y, ticks=years)
        figs.append(return_ic)

        # Free Cash Flow Margin
        fcf_margin_y = financial_metrics.get_fcf_margin(ticker=ticker, income=income_y, cashflow=cashflow_y, ticks=years)
        figs.append(fcf_margin_y)
        fcf_margin_q = financial_metrics.get_fcf_margin_q(ticker=ticker, income=income_q, cashflow=cashflow_q, ticks=quarters)
        figs.append(fcf_margin_q)

        # Operating Income Growth
        operating_income_growth_y = financial_metrics.get_oi_growth(ticker=ticker, income=income_y, ticks=years)
        figs.append(operating_income_growth_y)
        operating_income_growth_q = financial_metrics.get_oi_q_growth(ticker=ticker, income=income_q, ticks=quarters)
        figs.append(operating_income_growth_q)

        # Operating Margin
        om_values, om_bar = financial_metrics.get_operating_margin(ticker=ticker, income=income_y, ticks=years)
        figs.append(om_bar)
        om_q_values, om_bar_q = financial_metrics.get_operating_margin_q(ticker=ticker, income=income_q, ticks=quarters)
        figs.append(om_q_values)

        # Operating Margin Trend
        om_trend_y = financial_metrics.get_om_trend(ticker=ticker, om_data=om_values, ticks=years)
        figs.append(om_trend_y)
        om_trend_q = financial_metrics.get_om_q_trend(ticker=ticker, om_data=om_q_values, ticks=quarters)
        figs.append(om_trend_q)

        # Gross Margin
        gross_margin_y = financial_metrics.get_gross_margin(ticker=ticker, income=income_y, ticks=years)
        figs.append(gross_margin_y)
        gross_margin_q = financial_metrics.get_gross_q_margin(ticker=ticker, income=income_q, ticks=quarters)
        figs.append(gross_margin_q)

        # Technical Indicators
        history1, history3 = technical_indicators.get_historical_prices(ticker=ticker)
        closing_price = technical_indicators.plot_closing(ticker=ticker, history=history3)
        figs.append(closing_price)
        rsi, rsi_plot = technical_indicators.get_rsi(ticker=ticker, history=history3)
        figs.append(rsi_plot)
        rsi_price_plot = technical_indicators.plot_rsi_price(ticker=ticker, history=history3, r=rsi)
        figs.append(rsi_price_plot)
        macd_df, macd_plot = technical_indicators.get_macd(ticker=ticker, history=history1)
        figs.append(macd_plot)
        macd_indicators = technical_indicators.plot_macd_price_indicators(ticker=ticker, history=history1, m=macd_df)
        figs.append(macd_indicators)
        history_stoch, stoch_plot = technical_indicators.get_stoch_osc(ticker=ticker, history=history1)
        figs.append(stoch_plot)
        stoch_indicator_plot = technical_indicators.plot_price_stoch(ticker=ticker, history=history_stoch)
        figs.append(stoch_indicator_plot)


        price_targets.to_excel(writer, sheet_name=f"{symbol}")
        worksheet = writer.sheets[f"{symbol}"]
        row = 25
        for i, fig in enumerate(figs):  # save to system ram
            buf = BytesIO()
            if isinstance(fig, go.Figure):
                fig.write_image(buf, format="png")
            elif isinstance(fig, mplfig.Figure):
                fig.savefig(buf, format="png")
            else:
                print(f"Unknown fig type: {type(fig)}")
            buf.seek(0)

            # Write image and find new starting spot for next fig
            worksheet.insert_image(row, 1, f"fig_{i}.png", {"image_data": buf})
            row += 30

sql_conn.close()