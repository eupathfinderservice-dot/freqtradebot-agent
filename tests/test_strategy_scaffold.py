import importlib.util
import json
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
STRATEGY_PATH = ROOT / "user_data" / "strategies" / "EducationalEmaRsi.py"


class StrategyScaffoldTests(unittest.TestCase):
    def load_strategy(self):
        freqtrade_module = types.ModuleType("freqtrade")
        strategy_module = types.ModuleType("freqtrade.strategy")

        class IStrategy:
            pass

        strategy_module.IStrategy = IStrategy
        freqtrade_module.strategy = strategy_module
        pandas_module = types.ModuleType("pandas")
        pandas_module.DataFrame = type("DataFrame", (), {})

        with patch.dict(
            sys.modules,
            {
                "freqtrade": freqtrade_module,
                "freqtrade.strategy": strategy_module,
                "pandas": pandas_module,
            },
        ):
            spec = importlib.util.spec_from_file_location("educational_strategy", STRATEGY_PATH)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
        return module, IStrategy

    def test_strategy_loads_as_freqtrade_strategy(self):
        module, strategy_base = self.load_strategy()

        self.assertTrue(issubclass(module.EducationalEmaRsi, strategy_base))

    def test_required_indicator_entry_and_exit_methods_are_callable(self):
        module, _ = self.load_strategy()
        strategy = module.EducationalEmaRsi()

        for method_name in (
            "populate_indicators",
            "populate_entry_trend",
            "populate_exit_trend",
        ):
            with self.subTest(method=method_name):
                self.assertTrue(callable(getattr(strategy, method_name)))

    def test_configuration_keeps_live_features_disabled(self):
        config = json.loads((ROOT / "user_data" / "config.json").read_text(encoding="utf-8"))
        pairlist = json.loads((ROOT / "user_data" / "pairlist.json").read_text(encoding="utf-8"))

        self.assertIs(config["dry_run"], True)
        self.assertEqual(config["trading_mode"], "spot")
        self.assertFalse(config["telegram"]["enabled"])
        self.assertFalse(config["api_server"]["enabled"])
        self.assertEqual(config["exchange"]["key"], "")
        self.assertEqual(config["exchange"]["secret"], "")
        self.assertEqual(pairlist["exchange"]["pair_whitelist"], ["BTC/USDT", "ETH/USDT"])
        self.assertEqual(pairlist["pairlists"], [{"method": "StaticPairList"}])


if __name__ == "__main__":
    unittest.main()
