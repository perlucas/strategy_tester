import pandas as pd
import mplfinance as mpf
import numpy as np

from strategy import Strategy

class StrategyTester:

    def __init__(self, df: pd.DataFrame, st: Strategy, initial_funds = None):
        """
        Initializes the StrategyTester.

        Args:
            df (pd.DataFrame): The raw DataFrame containing the stock data. 
                It is expected to have 'Date', 'Open', 'High', 'Low', and 'Close/Last' columns.
            st (Strategy): An object that inherits from the Strategy class, 
                defining the trading logic.
            initial_funds (float, optional): The initial capital to be used for 
                the backtest simulation. If not provided, a default value will be 
                calculated in the earnings simulation. Defaults to None.
        """
        self._df = df
        self._st = st
        self._initial_funds = initial_funds
        self._prepare_df()

    
    def _prepare_df(self):
        """
        Prepares and cleans the input DataFrame.

        This method performs several key data cleaning and formatting operations:
        - Renames columns to a consistent format (e.g., 'Close/Last' to 'Close').
        - Converts the 'Date' column to datetime objects.
        - Sets the 'Date' column as the DataFrame index.
        - Sorts the data by date in ascending order.
        - Converts price-related columns ('Open', 'High', 'Low', 'Close') to numeric types,
            removing any currency symbols like '$'.
        - Filters the DataFrame to start from a specific date ('2024-09-04').
        """
        df = self._df

        # Rename columns to remove leading/trailing whitespace.
        df.columns = [col.strip() for col in df.columns]
        df = df.rename(columns={'Close/Last': 'Close'})

        # Convert the 'Date' column to datetime objects
        df['Date'] = pd.to_datetime(df['Date'])

        # Set the 'Date' column as the DataFrame index to facilitate time-based slicing and plotting.
        df.set_index('Date', inplace=True)

        # Sort the data by date in ascending order
        df.sort_index(ascending=True, inplace=True)

        # Convert price columns to numeric, removing the '$' sign
        for col in ['Open', 'High', 'Low', 'Close']:
            df[col] = df[col].astype(str).str.replace('$', '', regex=False).astype(float)

        # Filter the DataFrame to include data only from a specific start date onwards.
        df = df.loc['2024-09-04':]

        self._df = df

    
    def run(self):
        """
        Executes the trading strategy over the historical data.

        This method first allows the provided strategy to initialize the DataFrame,
        for example, by adding custom technical indicators. It then iterates through
        each row of the DataFrame, calling the strategy's `run_through` method
        to generate a trading signal ('L' for long, 'S' for short, or None).
        The resulting signals are stored in a new 'Signals' column in the DataFrame.
        """
        # Allow the strategy to add any custom indicators (e.g., moving averages) to the DataFrame.
        self._st.initialize_df(self._df)

        results = []
        for idx, date in enumerate(self._df.index):
            this_row = self._df.loc[date]
            # For each day, run the strategy's logic, providing the current day's data and all historical data up to that point.
            this_result = self._st.run_through(row=this_row, history=self._df.loc[:date])
            results.append(this_result)
        self._df['Signals'] = results


    def plot(self):
        """
        Generates and displays a multi-panel plot of the backtest results.

        The plot includes:
        - A primary candlestick chart of the stock price.
        - A volume chart.
        - Any additional indicator panels defined by the strategy (e.g., MACD, RSI).
        - Markers on the price chart for buy ('L') and sell ('S') signals.
        - A dedicated panel showing the cumulative percentage returns of the strategy over time.
        """
        # Define the initial height ratios for the main price chart (6 parts) and the volume chart (1 part).
        panel_ratios = (6, 1)

        # Get any additional plots and the number of panels required by the specific strategy (e.g., for MACD, RSI).
        addons_plots, addons_panels_count = self._st.render_addons(self._df)

        # Allocate space for the strategy's custom indicator panels, giving each 2 parts of the height ratio.
        panel_ratios += (2,) * addons_panels_count

        # Generate the plot objects for buy/sell signals to be overlaid on the main chart.
        signals_plot = self._plot_signals()

        # Calculate the panel ID for the earnings plot. It will be placed after the main chart (panel 0), volume (panel 1), and any custom addon panels.
        earnings_panel = 2 + addons_panels_count
        earnings_plot = self._plot_earnings(panel_id=earnings_panel)
        panel_ratios += (2,) # Add ratio for the earnings panel

        # Plot the candlestick chart interactively with all indicators
        mpf.plot(
            self._df,
            type='candle',
            style='charles',
            volume=True,
            title='Tesla Stock Candlestick Chart (from 2024-09-04)',
            ylabel='Price (USD)',
            ylabel_lower='Volume',
            addplot=(addons_plots + signals_plot + earnings_plot),
            panel_ratios=panel_ratios)
        
    
    def _plot_signals(self):
        """
        Generates plot objects for buy and sell signals.

        This helper method iterates through the 'Signals' column of the DataFrame.
        It creates lists of points where 'L' (long) and 'S' (short) signals
        occur, placing them slightly below or above the closing price for visibility.
        These points are then used to create scatter plot overlays for the main chart.

        Returns:
            list: A list of `mplfinance.make_addplot` objects for the signals.
        """
        longs = []
        shorts = []
        for idx in self._df.index:
            row = self._df.loc[idx]
            signal = row['Signals']
            # For a 'Long' signal, place an upward arrow marker slightly below the closing price for visibility.
            longs.append(row['Close'] * 0.85 if signal == 'L' else np.nan)
            # For a 'Short' signal, place a downward arrow marker slightly above the closing price for visibility.
            shorts.append(row['Close'] * 1.15 if signal == 'S' else np.nan)

        plots = []
        # Only create a plot for long signals if at least one long signal exists in the data.
        if longs.count(np.nan) != len(longs):
            plots.append(
                mpf.make_addplot(longs, type='scatter', color='green', marker=r'$\Uparrow$' , markersize=60),
            )
        
        if shorts.count(np.nan) != len(shorts):
            plots.append(
                mpf.make_addplot(shorts, type='scatter', color='red', marker=r'$\Downarrow$' , markersize=60),
            )
        return plots
    

    def _plot_earnings(self, panel_id):
        """
        Simulates trades and calculates cumulative returns for plotting.

        This method runs a simple backtest simulation based on the generated signals.
        It tracks a portfolio's value, executing buys on 'L' signals and sells
        on 'S' signals. It then calculates the cumulative percentage return at each
        point in time and generates a line plot for a separate panel.

        Args:
            panel_id (int): The ID of the panel where the earnings chart should be plotted.

        Returns:
            list: A list containing a single `mplfinance.make_addplot` object for the
                cumulative returns chart.
        """
        # Set the initial capital for the simulation. If not provided, it defaults to 5 times the closing price of the first day.
        initial_funds = self._initial_funds if self._initial_funds is not None else self._df.iloc[0]['Close'] * 5
        funds = initial_funds
        positions = 0  # 0 means no positions, > 0 means long positions (shares)
        position_size = 2 # Number of shares to trade

        cumulative_returns = []

        for idx in self._df.index:
            row = self._df.loc[idx]
            signal = row['Signals']
            
            # Simulate trades
            if signal == 'L' and positions == 0: # Buy signal and not in a position
                # Assume we buy 'position_size' shares
                positions = position_size
                funds -= positions * row['Close']
            elif signal == 'S' and positions > 0: # Sell signal and in a position
                # Assume we sell all our positions at once
                funds += positions * row['Close']
                positions = 0
            
            # Calculate the total value of the portfolio at the end of the day (cash + value of held shares).
            portfolio_value = funds + (positions * row['Close'])
            
            # Calculate the cumulative return as a percentage relative to the initial funds.
            returns_perc = ((portfolio_value / initial_funds) - 1) * 100
            cumulative_returns.append(returns_perc)

        return [
            mpf.make_addplot(
                cumulative_returns,
                panel=panel_id,
                type='line',
                color='blue',
                ylabel='Returns (%)',
                # Shade the area under the returns curve to visually distinguish between profit (above zero) and loss (below zero).
                fill_between=dict(y1=0, y2=cumulative_returns)
            )
        ]
            

