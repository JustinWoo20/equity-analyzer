from src import get_financials, financial_metrics

def analyze_stocks(stock_list):
    for stock in stock_list:
        # Obtain financial statements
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
            price_targets, ind, sec = financial_metrics.get_investor_confidence(ticker=ticker)
            print(price_targets)
            print(ind)
            print(sec)
        except KeyError:
            print(f"Missing data for {stock}")
            print("Beginning analysis of next stock")
            continue

        # peer_group_ttmpe =
