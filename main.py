import pandas as pd
import pandas_ta as ta
from strategy_tester import StrategyTester
from strategy import RandomStrategy, MACDStrategy, SMADeltaStrategy

def main():
    csv_file = 'TSLA.csv'

    # Load the data using pandas
    df = pd.read_csv(csv_file)

    strategy = RandomStrategy()
    # strategy = SMADeltaStrategy()
    # strategy = MACDStrategy()

    tester = StrategyTester(df=df, st=strategy)
    tester.run()
    tester.plot()
    

if __name__ == "__main__":
    main()