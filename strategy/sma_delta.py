import pandas as pd
from typing import Union
import mplfinance as mpf

from strategy import Strategy

class SMADeltaStrategy(Strategy):

    def __init__(self):
        super().__init__()
        self.prev_sma = None


    def initialize_df(self, df: pd.DataFrame) -> None:
        # Add custom indicators here if any. These will be used for running the strategy
        df.ta.sma(length=21, append=True)
        # df.ta.macd(append=True)


    def run_through(self, row: pd.Series, history: pd.DataFrame) -> Union[str, None]:
        signal = None

        current_sma = row['SMA_21']

        if self.prev_sma is not None:
            delta = (current_sma - self.prev_sma)/self.prev_sma
            if delta > 0.01:
                signal = 'L'
            elif delta < -0.01:
                signal = 'S'

        self.prev_sma = current_sma

        return signal
    

    def render_addons(self, df: pd.DataFrame):
        # ap0 = mpf.make_addplot(df['SMA_21'], color='red')
        # ap1 = mpf.make_addplot(df['SMA_100'], color='green')
        print(df.iloc[0])

        return [
            mpf.make_addplot(df['SMA_21'], color='red')
        ], 0


        # return ([ap0, ap1], 0)
        # return [], 0
