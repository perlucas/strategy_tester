from abc import ABC, abstractmethod
import pandas as pd
from typing import Union, Tuple, List


class Strategy(ABC):

    @abstractmethod
    def initialize_df(self, df: pd.DataFrame) -> None:
        """
        Called once before the backtest loop.
        Implement this method to add any custom technical indicators your strategy
        requires to the main DataFrame.

        Args:
            df (pd.DataFrame): The DataFrame containing the historical price data.
                               This DataFrame is modified in-place.
        """
        pass

    @abstractmethod
    def run_through(self, row: pd.Series, history: pd.DataFrame) -> Union[str, None]:
        """
        Executes the strategy logic for a single time step (e.g., one day).

        This method is called for each row in the DataFrame. Based on the data
        in the current row and the historical data, it should decide whether to
        generate a trading signal.

        Args:
            row (pd.Series): The Series object representing the data for the
                             current time step.
            history (pd.DataFrame): A DataFrame containing all historical data up
                                    to and including the current time step.

        Returns:
            Union[str, None]: A signal string: 'L' for a long/buy signal,
                              'S' for a short/sell signal, or None for no action.
        """
        pass

    @abstractmethod
    def render_addons(self, df: pd.DataFrame) -> Tuple[List, int]:
        """
        Generates additional plots to be displayed with the main chart.

        Implement this method to create visualizations for your strategy's
        custom indicators (e.g., MACD, SMA lines).

        Args:
            df (pd.DataFrame): The complete DataFrame with historical data and
                               any added indicators.

        Returns:
            Tuple[List, int]: A tuple containing:
            - A list of `mplfinance.make_addplot` objects.
            - An integer representing the number of additional panels these
              plots require. For example, if you return 2 plots and want them
              on the same new panel, this value should be 1.
        """
        pass
