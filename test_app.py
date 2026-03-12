"""Tests for SwitzerlandStocks API."""

import unittest
from unittest.mock import patch, MagicMock
import pandas as pd
from app import app, resolve_symbol, format_number


class TestResolveSymbol(unittest.TestCase):
    def test_known_symbol(self):
        self.assertEqual(resolve_symbol("NESN"), "NESN.SW")
        self.assertEqual(resolve_symbol("ROG"), "ROG.SW")

    def test_already_suffixed(self):
        self.assertEqual(resolve_symbol("NESN.SW"), "NESN.SW")

    def test_unknown_symbol(self):
        self.assertEqual(resolve_symbol("XYZ"), "XYZ.SW")

    def test_case_insensitive(self):
        self.assertEqual(resolve_symbol("nesn"), "NESN.SW")


class TestFormatNumber(unittest.TestCase):
    def test_none(self):
        self.assertEqual(format_number(None), "None")

    def test_nan(self):
        self.assertEqual(format_number(float("nan")), "None")

    def test_int(self):
        self.assertEqual(format_number(42), "42")

    def test_float(self):
        self.assertEqual(format_number(3.14), "3.14")

    def test_string(self):
        self.assertEqual(format_number("hello"), "hello")


class TestAPIEndpoints(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_index(self):
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(data["name"], "SwitzerlandStocks API")
        self.assertIn("NESN", data["supported_symbols"])

    def test_missing_symbol(self):
        resp = self.client.get("/query?function=OVERVIEW")
        self.assertEqual(resp.status_code, 400)

    def test_missing_function(self):
        resp = self.client.get("/query?symbol=NESN")
        self.assertEqual(resp.status_code, 400)

    def test_unsupported_function(self):
        resp = self.client.get("/query?function=INVALID&symbol=NESN")
        self.assertEqual(resp.status_code, 400)

    @patch("app.yf.Ticker")
    def test_global_quote(self, mock_ticker_cls):
        mock_ticker = MagicMock()
        mock_ticker.info = {
            "regularMarketPrice": 85.50,
            "regularMarketOpen": 84.00,
            "regularMarketDayHigh": 86.00,
            "regularMarketDayLow": 83.50,
            "regularMarketVolume": 5000000,
            "regularMarketPreviousClose": 84.00,
        }
        mock_ticker_cls.return_value = mock_ticker

        resp = self.client.get("/query?function=GLOBAL_QUOTE&symbol=NESN")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn("Global Quote", data)
        quote = data["Global Quote"]
        self.assertEqual(quote["01. symbol"], "NESN")
        self.assertEqual(quote["05. price"], "85.5")
        self.assertEqual(quote["09. change"], "1.5000")
        self.assertIn("%", quote["10. change percent"])

    @patch("app.yf.Ticker")
    def test_overview(self, mock_ticker_cls):
        mock_ticker = MagicMock()
        mock_ticker.info = {
            "regularMarketPrice": 85.50,
            "longName": "Nestle S.A.",
            "quoteType": "EQUITY",
            "exchange": "EBS",
            "currency": "CHF",
            "country": "Switzerland",
            "sector": "Consumer Defensive",
            "industry": "Packaged Foods",
            "marketCap": 250000000000,
            "trailingPE": 22.5,
            "dividendYield": 0.03,
        }
        mock_ticker_cls.return_value = mock_ticker

        resp = self.client.get("/query?function=OVERVIEW&symbol=NESN")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(data["Symbol"], "NESN")
        self.assertEqual(data["Name"], "Nestle S.A.")
        self.assertEqual(data["MarketCapitalization"], "250000000000")

    @patch("app.yf.Ticker")
    def test_time_series_daily(self, mock_ticker_cls):
        mock_ticker = MagicMock()
        dates = pd.date_range("2024-01-01", periods=3, freq="B")
        mock_hist = pd.DataFrame(
            {
                "Open": [80.0, 81.0, 82.0],
                "High": [82.0, 83.0, 84.0],
                "Low": [79.0, 80.0, 81.0],
                "Close": [81.0, 82.0, 83.0],
                "Volume": [1000000, 1100000, 1200000],
            },
            index=dates,
        )
        mock_ticker.history.return_value = mock_hist
        mock_ticker_cls.return_value = mock_ticker

        resp = self.client.get("/query?function=TIME_SERIES_DAILY&symbol=NESN")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn("Meta Data", data)
        self.assertIn("Time Series (Daily)", data)
        self.assertEqual(data["Meta Data"]["2. Symbol"], "NESN")
        ts = data["Time Series (Daily)"]
        self.assertEqual(len(ts), 3)
        self.assertIn("2024-01-01", ts)
        self.assertEqual(ts["2024-01-01"]["4. close"], "81.0000")

    @patch("app.yf.Ticker")
    def test_network_error(self, mock_ticker_cls):
        mock_ticker_cls.side_effect = Exception("Network error")
        resp = self.client.get("/query?function=GLOBAL_QUOTE&symbol=NESN")
        self.assertEqual(resp.status_code, 502)
        data = resp.get_json()
        self.assertIn("Error Message", data)


if __name__ == "__main__":
    unittest.main()
