# Educational Freqtrade dry-run scaffold

This repository is a small, educational **Freqtrade spot** bot scaffold. Its
EMA/RSI example is not a recommendation, has no proven edge, and does not
promise or guarantee profits. Markets can lose value. Keep live trading and
exchange credentials disabled, review the strategy, and run your own local
backtests before considering any use.

## What is included

- `user_data/strategies/EducationalEmaRsi.py` - a long-only EMA crossover
  example with an RSI entry filter.
- `user_data/config.json` - spot mode, dry-run enabled, no exchange secrets,
  and conservative example stake and trade limits.
- `user_data/pairlist.json` - a small static BTC/USDT and ETH/USDT starter
  pairlist. Confirm these markets are available on your chosen exchange.
- `tests/test_strategy_scaffold.py` - standard-library checks for strategy
  loading, required methods, and safety settings.

## Set up

Install Freqtrade by following its
[official installation guide](https://www.freqtrade.io/en/stable/installation/).
Then, from this repository root, initialize the user directory:

```shell
freqtrade create-userdir --userdir user_data
```

The starter config uses Binance public market data and does not need API keys
for market-data access. Do not add credentials to this example config.

## Validate and backtest

Run the scaffold checks with Python's standard library:

```shell
python -m unittest discover -s tests -v
```

Download historical candles for the configured pairs, then backtest. The
pairlist file is supplied as a second config so you can edit it independently:

```shell
freqtrade download-data --config user_data/config.json --config user_data/pairlist.json --timeframes 5m --days 180
freqtrade backtesting --config user_data/config.json --config user_data/pairlist.json --strategy EducationalEmaRsi --timerange 20240101-
```

Use a representative historical period, account for fees and slippage, and
inspect results for overfitting and risk. A successful backtest does not
predict future performance.

## Start a dry-run

Only after reviewing the config and backtest, start the simulation:

```shell
freqtrade trade --config user_data/config.json --config user_data/pairlist.json --strategy EducationalEmaRsi
```

`dry_run` is `true`; trading mode is spot; Telegram, the API server, margin,
and exchange credentials are not configured. Do not set `dry_run` to `false`
or add live-trading credentials as part of this scaffold.

See the [Freqtrade documentation](https://www.freqtrade.io/en/stable/) for
installation, configuration, strategy, and command details.
