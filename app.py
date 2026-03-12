"""
SwitzerlandStocks API - Swiss stock data in AlphaVantage-compatible format.

Sources Swiss stock data via yfinance (Yahoo Finance) and returns responses
matching the AlphaVantage API format for OVERVIEW, GLOBAL_QUOTE, and
TIME_SERIES_DAILY endpoints.

Swiss stocks on Yahoo Finance use the .SW suffix (e.g., NESN.SW for Nestle).
"""

import datetime
from flask import Flask, request, jsonify
import yfinance as yf

app = Flask(__name__)

# Major Swiss stocks: ticker symbol -> Yahoo Finance symbol (.SW suffix)
SWISS_STOCKS = {
    "NESN": "NESN.SW",
    "NOVN": "NOVN.SW",
    "ROG": "ROG.SW",
    "UBSG": "UBSG.SW",
    "CSGN": "CSGN.SW",
    "ABBN": "ABBN.SW",
    "SREN": "SREN.SW",
    "ZURN": "ZURN.SW",
    "GIVN": "GIVN.SW",
    "SIKA": "SIKA.SW",
    "GEBN": "GEBN.SW",
    "LONN": "LONN.SW",
    "SCMN": "SCMN.SW",
    "SLHN": "SLHN.SW",
    "BAER": "BAER.SW",
    "SGSN": "SGSN.SW",
    "CFR": "CFR.SW",
    "ALC": "ALC.SW",
    "BARN": "BARN.SW",
    "SOON": "SOON.SW",
    "PGHN": "PGHN.SW",
    "STMN": "STMN.SW",
    "TEMN": "TEMN.SW",
    "HOLN": "HOLN.SW",
    "LOGN": "LOGN.SW",
    "LISN": "LISN.SW",
    "VACN": "VACN.SW",
    "SIGN": "SIGN.SW",
    "BION": "BION.SW",
    "SRENH": "SRENH.SW",
}


def resolve_symbol(symbol):
    """Resolve a symbol to its Yahoo Finance equivalent.

    Accepts:
    - Plain Swiss ticker (e.g., 'NESN') -> mapped to 'NESN.SW'
    - Already suffixed (e.g., 'NESN.SW') -> used as-is
    - Any other symbol -> '.SW' appended if no dot present
    """
    symbol = symbol.upper().strip()
    if symbol in SWISS_STOCKS:
        return SWISS_STOCKS[symbol]
    if ".SW" in symbol:
        return symbol
    # Try appending .SW for unknown Swiss tickers
    return f"{symbol}.SW"


def format_number(value):
    """Format a number as a string, returning 'None' for missing values."""
    if value is None or (isinstance(value, float) and str(value) == "nan"):
        return "None"
    if isinstance(value, (int, float)):
        return str(value)
    return str(value)


def get_overview(symbol):
    """Return company overview in AlphaVantage OVERVIEW format."""
    yf_symbol = resolve_symbol(symbol)
    ticker = yf.Ticker(yf_symbol)
    info = ticker.info

    if not info or info.get("regularMarketPrice") is None:
        return {"Error Message": f"Invalid API call. No data found for symbol: {symbol}"}

    return {
        "Symbol": symbol.upper(),
        "AssetType": info.get("quoteType", "Common Stock"),
        "Name": info.get("longName", info.get("shortName", "N/A")),
        "Description": info.get("longBusinessSummary", "N/A"),
        "CIK": "N/A",
        "Exchange": info.get("exchange", "SIX Swiss Exchange"),
        "Currency": info.get("currency", "CHF"),
        "Country": info.get("country", "Switzerland"),
        "Sector": info.get("sector", "N/A"),
        "Industry": info.get("industry", "N/A"),
        "Address": info.get("address1", "N/A"),
        "OfficialSite": info.get("website", "N/A"),
        "FiscalYearEnd": info.get("fiscalYearEnd", "N/A") if info.get("fiscalYearEnd") else "N/A",
        "LatestQuarter": info.get("mostRecentQuarter", "N/A"),
        "MarketCapitalization": format_number(info.get("marketCap")),
        "EBITDA": format_number(info.get("ebitda")),
        "PERatio": format_number(info.get("trailingPE")),
        "PEGRatio": format_number(info.get("pegRatio")),
        "BookValue": format_number(info.get("bookValue")),
        "DividendPerShare": format_number(info.get("dividendRate")),
        "DividendYield": format_number(info.get("dividendYield")),
        "EPS": format_number(info.get("trailingEps")),
        "RevenuePerShareTTM": format_number(info.get("revenuePerShare")),
        "ProfitMargin": format_number(info.get("profitMargins")),
        "OperatingMarginTTM": format_number(info.get("operatingMargins")),
        "ReturnOnAssetsTTM": format_number(info.get("returnOnAssets")),
        "ReturnOnEquityTTM": format_number(info.get("returnOnEquity")),
        "RevenueTTM": format_number(info.get("totalRevenue")),
        "GrossProfitTTM": format_number(info.get("grossProfits")),
        "DilutedEPSTTM": format_number(info.get("trailingEps")),
        "QuarterlyEarningsGrowthYOY": format_number(info.get("earningsQuarterlyGrowth")),
        "QuarterlyRevenueGrowthYOY": format_number(info.get("revenueGrowth")),
        "AnalystTargetPrice": format_number(info.get("targetMeanPrice")),
        "TrailingPE": format_number(info.get("trailingPE")),
        "ForwardPE": format_number(info.get("forwardPE")),
        "PriceToSalesRatioTTM": format_number(info.get("priceToSalesTrailing12Months")),
        "PriceToBookRatio": format_number(info.get("priceToBook")),
        "EVToRevenue": format_number(info.get("enterpriseToRevenue")),
        "EVToEBITDA": format_number(info.get("enterpriseToEbitda")),
        "Beta": format_number(info.get("beta")),
        "52WeekHigh": format_number(info.get("fiftyTwoWeekHigh")),
        "52WeekLow": format_number(info.get("fiftyTwoWeekLow")),
        "50DayMovingAverage": format_number(info.get("fiftyDayAverage")),
        "200DayMovingAverage": format_number(info.get("twoHundredDayAverage")),
        "SharesOutstanding": format_number(info.get("sharesOutstanding")),
        "DividendDate": info.get("dividendDate", "N/A") if info.get("dividendDate") else "N/A",
        "ExDividendDate": info.get("exDividendDate", "N/A") if info.get("exDividendDate") else "N/A",
    }


def get_global_quote(symbol):
    """Return latest quote in AlphaVantage GLOBAL_QUOTE format."""
    yf_symbol = resolve_symbol(symbol)
    ticker = yf.Ticker(yf_symbol)
    info = ticker.info

    if not info or info.get("regularMarketPrice") is None:
        return {"Error Message": f"Invalid API call. No data found for symbol: {symbol}"}

    price = info.get("regularMarketPrice", 0)
    prev_close = info.get("regularMarketPreviousClose", 0)
    change = price - prev_close if price and prev_close else 0
    change_pct = (change / prev_close * 100) if prev_close else 0

    return {
        "Global Quote": {
            "01. symbol": symbol.upper(),
            "02. open": format_number(info.get("regularMarketOpen")),
            "03. high": format_number(info.get("regularMarketDayHigh")),
            "04. low": format_number(info.get("regularMarketDayLow")),
            "05. price": format_number(price),
            "06. volume": format_number(info.get("regularMarketVolume")),
            "07. latest trading day": datetime.date.today().isoformat(),
            "08. previous close": format_number(prev_close),
            "09. change": f"{change:.4f}",
            "10. change percent": f"{change_pct:.4f}%",
        }
    }


def get_time_series_daily(symbol, outputsize="compact"):
    """Return daily time series in AlphaVantage TIME_SERIES_DAILY format."""
    yf_symbol = resolve_symbol(symbol)
    ticker = yf.Ticker(yf_symbol)

    period = "100d" if outputsize == "compact" else "max"
    hist = ticker.history(period=period)

    if hist.empty:
        return {"Error Message": f"Invalid API call. No data found for symbol: {symbol}"}

    last_date = hist.index[-1].strftime("%Y-%m-%d") if len(hist) > 0 else "N/A"
    meta_data = {
        "1. Information": "Daily Prices (open, high, low, close) and Volumes",
        "2. Symbol": symbol.upper(),
        "3. Last Refreshed": last_date,
        "4. Output Size": "Compact" if outputsize == "compact" else "Full size",
        "5. Time Zone": "Europe/Zurich",
    }

    time_series = {}
    for date, row in hist.iterrows():
        date_str = date.strftime("%Y-%m-%d")
        time_series[date_str] = {
            "1. open": f"{row['Open']:.4f}",
            "2. high": f"{row['High']:.4f}",
            "3. low": f"{row['Low']:.4f}",
            "4. close": f"{row['Close']:.4f}",
            "5. volume": str(int(row["Volume"])),
        }

    return {
        "Meta Data": meta_data,
        "Time Series (Daily)": time_series,
    }


@app.route("/query", methods=["GET"])
def query():
    """Main API endpoint mimicking AlphaVantage's /query interface.

    Parameters:
        function: OVERVIEW | GLOBAL_QUOTE | TIME_SERIES_DAILY
        symbol: Swiss stock ticker (e.g., NESN, NOVN, ROG)
        outputsize: compact (default) | full (only for TIME_SERIES_DAILY)
        apikey: accepted but ignored (for AlphaVantage compatibility)
    """
    func = request.args.get("function", "").upper()
    symbol = request.args.get("symbol", "")
    outputsize = request.args.get("outputsize", "compact").lower()

    if not symbol:
        return jsonify({"Error Message": "Missing required parameter: symbol"}), 400

    if not func:
        return jsonify({"Error Message": "Missing required parameter: function"}), 400

    try:
        if func == "OVERVIEW":
            result = get_overview(symbol)
        elif func == "GLOBAL_QUOTE":
            result = get_global_quote(symbol)
        elif func == "TIME_SERIES_DAILY":
            result = get_time_series_daily(symbol, outputsize)
        else:
            return jsonify({
                "Error Message": f"Unsupported function: {func}. "
                "Supported functions: OVERVIEW, GLOBAL_QUOTE, TIME_SERIES_DAILY"
            }), 400
    except Exception as e:
        return jsonify({
            "Error Message": f"Failed to fetch data for {symbol}: {str(e)}"
        }), 502

    return jsonify(result)


@app.route("/", methods=["GET"])
def index():
    """Health check and API info endpoint."""
    return jsonify({
        "name": "SwitzerlandStocks API",
        "description": "Swiss stock data in AlphaVantage-compatible format",
        "version": "1.0.0",
        "endpoints": {
            "/query?function=OVERVIEW&symbol=NESN": "Company overview",
            "/query?function=GLOBAL_QUOTE&symbol=NESN": "Latest quote",
            "/query?function=TIME_SERIES_DAILY&symbol=NESN": "Daily time series",
        },
        "source": "Yahoo Finance (SIX Swiss Exchange)",
        "supported_symbols": list(SWISS_STOCKS.keys()),
    })


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
