import pandas as pd
from typing import Union
import mplfinance as mpf
from random import randint
from datetime import datetime

from strategy import Strategy

class RandomStrategy(Strategy):

    def initialize_df(self, df: pd.DataFrame) -> None:
        # Add custom indicators here if any. These will be used for running the strategy
        # df.ta.sma(length=21, append=True)
        # df.ta.sma(length=100, append=True)
        return


    def run_through(self, row: pd.Series, history: pd.DataFrame) -> Union[str, None]:
        # if row.name == datetime.fromisoformat('2024-10-16'):
        #     return 'L'

        # return None
        decision = randint(1, 3)
        if decision == 1:
            return 'L'
        elif decision == 2:
            return 'S'
        return None
    

    def render_addons(self, df: pd.DataFrame):
        # ap0 = mpf.make_addplot(df['SMA_21'], color='red')
        # ap1 = mpf.make_addplot(df['SMA_100'], color='green')


        # return ([ap0, ap1], 0)
        return [], 0
