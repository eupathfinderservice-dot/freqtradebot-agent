from pandas import DataFrame

from freqtrade.strategy import IStrategy


class EducationalEmaRsi(IStrategy):
    """Illustrative long-only EMA crossover strategy with an RSI filter."""

    INTERFACE_VERSION = 3

    timeframe = "5m"
    can_short = False
    process_only_new_candles = True
    startup_candle_count = 30

    minimal_roi = {
        "0": 0.04,
        "60": 0.02,
        "180": 0.01,
        "360": 0,
    }
    stoploss = -0.10

    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe["ema_fast"] = dataframe["close"].ewm(span=12, adjust=False).mean()
        dataframe["ema_slow"] = dataframe["close"].ewm(span=26, adjust=False).mean()

        change = dataframe["close"].diff()
        average_gain = change.clip(lower=0).rolling(window=14, min_periods=14).mean()
        average_loss = -change.clip(upper=0).rolling(window=14, min_periods=14).mean()
        relative_strength = average_gain / average_loss
        dataframe["rsi"] = 100 - (100 / (1 + relative_strength))
        return dataframe

    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        crossed_up = (
            (dataframe["ema_fast"] > dataframe["ema_slow"])
            & (dataframe["ema_fast"].shift(1) <= dataframe["ema_slow"].shift(1))
        )
        enter = crossed_up & (dataframe["rsi"] < 70) & (dataframe["volume"] > 0)
        dataframe.loc[enter, "enter_long"] = 1
        dataframe.loc[enter, "enter_tag"] = "ema_cross_rsi"
        return dataframe

    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        crossed_down = (
            (dataframe["ema_fast"] < dataframe["ema_slow"])
            & (dataframe["ema_fast"].shift(1) >= dataframe["ema_slow"].shift(1))
        )
        exit_signal = crossed_down & (dataframe["volume"] > 0)
        dataframe.loc[exit_signal, "exit_long"] = 1
        dataframe.loc[exit_signal, "exit_tag"] = "ema_cross_down"
        return dataframe
