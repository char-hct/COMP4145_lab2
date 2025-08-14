import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from trading_strategy import get_stock_data, calculate_moving_averages, identify_golden_cross, implement_strategy, analyze_results

st.set_page_config(page_title="Trading Strategy Dashboard", layout="wide")

# Load and process data
@st.cache_data
def load_data():
    data = get_stock_data("MSFT")
    data = calculate_moving_averages(data)
    data = identify_golden_cross(data)
    positions = implement_strategy(data)
    return data, positions

data, positions = load_data()

# Sidebar navigation
page = st.sidebar.radio("Select Page", ["Price Chart", "Trade Statistics", "Detailed Trades"])

if page == "Price Chart":
    st.title("MSFT Price Chart with Moving Averages and Trades")
    fig, ax = plt.subplots(figsize=(14, 6))
    ax.plot(data.index, data['Close'], label='Close Price', color='blue')
    ax.plot(data.index, data['MA50'], label='MA50', color='orange')
    ax.plot(data.index, data['MA200'], label='MA200', color='green')

    # Plot buy/sell points
    for _, trade in positions.iterrows():
        ax.scatter(trade['BuyDate'], trade['BuyPrice'], color='red', marker='o', s=80, label='Buy')
        ax.scatter(trade['SellDate'], trade['SellPrice'], color='purple', marker='o', s=80, label='Sell')
    # Avoid duplicate legend entries
    handles, labels = plt.gca().get_legend_handles_labels()
    by_label = dict(zip(labels, handles))
    ax.legend(by_label.values(), by_label.keys())
    ax.set_xlabel('Date')
    ax.set_ylabel('Price (USD)')
    st.pyplot(fig)

elif page == "Trade Statistics":
    st.title("Trade Statistics Summary")
    if positions.empty:
        st.write("No trading signals detected.")
    else:
        total_trades = len(positions)
        win_trades = len(positions[positions['ProfitPct'] > 0])
        loss_trades = total_trades - win_trades
        win_rate = win_trades / total_trades * 100 if total_trades > 0 else 0
        avg_profit = positions['ProfitPct'].mean()
        avg_win = positions[positions['ProfitPct'] > 0]['ProfitPct'].mean() if win_trades > 0 else 0
        avg_loss = positions[positions['ProfitPct'] <= 0]['ProfitPct'].mean() if loss_trades > 0 else 0
        avg_holding = positions['HoldingDays'].mean()
        target_reached = len(positions[positions['SellReason'] == 'Target reached'])
        max_period = len(positions[positions['SellReason'] == 'Max holding period'])
        st.metric("Total Trades", total_trades)
        st.metric("Winning Trades", win_trades)
        st.metric("Losing Trades", loss_trades)
        st.metric("Win Rate (%)", f"{win_rate:.2f}")
        st.metric("Average Profit (%)", f"{avg_profit:.2f}")
        st.metric("Average Win (%)", f"{avg_win:.2f}")
        st.metric("Average Loss (%)", f"{avg_loss:.2f}")
        st.metric("Average Holding Days", f"{avg_holding:.1f}")
        st.metric("Target Reached Trades", target_reached)
        st.metric("Max Holding Period Trades", max_period)

elif page == "Detailed Trades":
    st.title("Detailed Trade Records")
    if positions.empty:
        st.write("No trades to display.")
    else:
        st.dataframe(positions)
