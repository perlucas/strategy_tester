import pandas as pd
from typing import Union
import mplfinance as mpf
from random import randint
from datetime import datetime

from strategy import Strategy

class MACDStrategy(Strategy):

    def __init__(self):
        super().__init__()
        self.prev_blue = None
        self.prev_orange = None


    def initialize_df(self, df: pd.DataFrame) -> None:
        # Add custom indicators here if any. These will be used for running the strategy
        # df.ta.sma(length=21, append=True)
        df.ta.macd(append=True)


    def run_through(self, row: pd.Series, history: pd.DataFrame) -> Union[str, None]:
        current_blue = row['MACD_12_26_9']
        current_orange = row['MACDs_12_26_9']

        signal = None

        if self.prev_blue is not None and current_blue is not None:
            if self.prev_blue <= self.prev_orange and current_blue > current_orange:
                # Buy signal!
                signal = 'L'
            elif self.prev_blue >= self.prev_orange and current_blue < current_orange:
                # Sell signal!
                signal = 'S'

        self.prev_blue = current_blue
        self.prev_orange = current_orange


        return signal
    

    def render_addons(self, df: pd.DataFrame):
        # ap0 = mpf.make_addplot(df['SMA_21'], color='red')
        # ap1 = mpf.make_addplot(df['SMA_100'], color='green')
        print(df.iloc[0])

        return [
            mpf.make_addplot(df['MACD_12_26_9'], color='blue', panel=2, ylabel='MACD'),
            mpf.make_addplot(df['MACDs_12_26_9'], color='orange', panel=2),
            mpf.make_addplot(df['MACDh_12_26_9'], type='bar', color='grey', panel=2, alpha=0.5)
        ], 1


        # return ([ap0, ap1], 0)
        # return [], 0
