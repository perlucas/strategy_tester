# Stock Trading Strategy Tester

This project is a Python-based tool for backtesting stock trading strategies using historical data. It allows you to define your own trading strategies, apply them to a dataset (e.g., a CSV file with stock prices), and visualize the results, including buy/sell signals and the strategy's performance over time.

## How it Works

The core of the project is the `StrategyTester` class, which takes a pandas DataFrame with historical stock data and a strategy object. It iterates through the data day by day, feeding the data to the strategy, which in turn generates trading signals (`L` for long/buy, `S` for short/sell).

The results are then plotted using `mplfinance`, showing:
- A candlestick chart of the stock price.
- Buy and sell signals overlaid on the price chart.
- Volume data.
- Custom indicators (if your strategy provides them).
- A panel showing the cumulative returns of the strategy.

## Setting up Your Own Strategy

To create your own trading strategy, you need to create a new Python file in the `strategy` directory and define a class that inherits from the `Strategy` base class (defined in `strategy/strategy.py`).

Your custom strategy class must implement three methods:

1.  **`initialize_df(self, df: pd.DataFrame) -> None`**:
    This method is called once before the backtest begins. You should use it to add any technical indicators your strategy needs to the main DataFrame. The `pandas-ta` library is available for this purpose.

    *Example*:
    ```python
    import pandas_ta as ta

    def initialize_df(self, df: pd.DataFrame) -> None:
        df.ta.sma(length=50, append=True) # Add a 50-day SMA
        df.ta.rsi(append=True) # Add RSI
    ```

2.  **`run_through(self, row: pd.Series, history: pd.DataFrame) -> Union[str, None]`**:
    This method is called for each day (each row) in the dataset. It contains the core logic of your strategy. Based on the data in the current `row` and the `history`, you decide whether to generate a buy or sell signal.

    *Returns*:
    - `'L'` for a long/buy signal.
    - `'S'` for a short/sell signal.
    - `None` for no action.

    *Example*:
    ```python
    def run_through(self, row: pd.Series, history: pd.DataFrame) -> Union[str, None]:
        if row['Close'] > row['SMA_50'] and row['RSI_14'] < 30:
            return 'L' # Buy if price is above 50-day SMA and RSI is below 30
        elif row['Close'] < row['SMA_50'] and row['RSI_14'] > 70:
            return 'S' # Sell if price is below 50-day SMA and RSI is above 70
        return None
    ```

3.  **`render_addons(self, df: pd.DataFrame) -> Tuple[List, int]`**:
    This method allows you to add custom plots to the results chart, such as lines for your indicators.

    *Returns*:
    - A tuple containing:
        - A list of `mplfinance.make_addplot` objects.
        - An integer for the number of additional panels these plots should occupy.

    *Example*:
    ```python
    import mplfinance as mpf

    def render_addons(self, df: pd.DataFrame) -> Tuple[List, int]:
        # Plot the 50-day SMA on the main chart (panel 0)
        sma_plot = mpf.make_addplot(df['SMA_50'], color='blue')
        
        # Plot the RSI on a new panel
        rsi_plot = mpf.make_addplot(df['RSI_14'], panel=1, color='purple', ylabel='RSI')

        return [sma_plot, rsi_plot], 1 # Return the plots and specify 1 new panel
    ```

## How to Use the Project

1.  **Install Dependencies**:
    Make sure you have the required libraries installed. You can find them in `requirements.txt`.
    ```bash
    pip install -r requirements.txt
    ```

2.  **Provide Data**:
    Place your historical stock data in a CSV file in the root directory. The default file is `TSLA.csv`. The CSV should have at least the following columns: `Date`, `Open`, `High`, `Low`, `Close/Last`.

3.  **Create Your Strategy**:
    Follow the instructions in the "Setting up Your Own Strategy" section to create your strategy file in the `strategy` directory.

4.  **Run the Backtest**:
    Open `main.py` and import your new strategy. Then, instantiate your strategy and pass it to the `StrategyTester`.

    *Example*:
    ```python
    from strategy import MyAwesomeStrategy # Import your strategy

    def main():
        csv_file = 'TSLA.csv'
        df = pd.read_csv(csv_file)

        # strategy = RandomStrategy()
        # strategy = SMADeltaStrategy()
        strategy = MyAwesomeStrategy() # Use your strategy

        tester = StrategyTester(df=df, st=strategy)
        tester.run()
        tester.plot()

    if __name__ == "__main__":
        main()
    ```

5.  **Execute**:
    Run the `main.py` file from your terminal:
    ```bash
    python main.py
    ```

This will run the backtest and display the results chart.
