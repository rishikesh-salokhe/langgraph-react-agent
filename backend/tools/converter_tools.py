from langchain.tools import tool

CONVERSIONS = {
    # Length → base: meters
    "meters": 1, "km": 1000, "cm": 0.01, "mm": 0.001,
    "miles": 1609.344, "feet": 0.3048, "inches": 0.0254, "yards": 0.9144,
    # Weight → base: grams
    "grams": 1, "kg": 1000, "mg": 0.001, "lbs": 453.592, "oz": 28.3495,
    # Volume → base: liters
    "liters": 1, "ml": 0.001, "gallons": 3.78541,
    "cups": 0.236588, "fl_oz": 0.0295735,
    # Time → base: seconds
    "seconds": 1, "minutes": 60, "hours": 3600,
    "days": 86400, "weeks": 604800,
    # Speed → base: km/h
    "kmh": 1, "mph": 1.60934, "ms": 3.6, "knots": 1.852,
}

TEMP_UNITS = {"celsius", "fahrenheit", "kelvin"}


def _convert_temperature(value: float, fu: str, tu: str) -> str:
    if fu == "celsius" and tu == "fahrenheit":
        return f"{value}°C = {value * 9/5 + 32:.4f}°F"
    if fu == "fahrenheit" and tu == "celsius":
        return f"{value}°F = {(value - 32) * 5/9:.4f}°C"
    if fu == "celsius" and tu == "kelvin":
        return f"{value}°C = {value + 273.15:.4f}K"
    if fu == "kelvin" and tu == "celsius":
        return f"{value}K = {value - 273.15:.4f}°C"
    if fu == "fahrenheit" and tu == "kelvin":
        return f"{value}°F = {(value - 32) * 5/9 + 273.15:.4f}K"
    if fu == "kelvin" and tu == "fahrenheit":
        return f"{value}K = {(value - 273.15) * 9/5 + 32:.4f}°F"
    return f"Same unit: {value}"


@tool
def unit_converter(value: float, from_unit: str, to_unit: str) -> str:
    """Convert between units.
    Supports: km/miles/meters/feet/inches/cm/yards/mm,
              kg/lbs/grams/oz/mg,
              celsius/fahrenheit/kelvin,
              liters/gallons/ml/cups/fl_oz,
              hours/minutes/seconds/days/weeks,
              kmh/mph/ms/knots
    Example: value=100, from_unit='km', to_unit='miles'
    """
    fu, tu = from_unit.lower(), to_unit.lower()

    if fu in TEMP_UNITS or tu in TEMP_UNITS:
        return _convert_temperature(value, fu, tu)

    if fu not in CONVERSIONS or tu not in CONVERSIONS:
        available = ", ".join(CONVERSIONS.keys()) + ", celsius, fahrenheit, kelvin"
        return f"Unknown unit. Available: {available}"

    result = value * CONVERSIONS[fu] / CONVERSIONS[tu]
    return f"{value} {from_unit} = {result:.6g} {to_unit}"


@tool
def currency_converter(amount: float, from_currency: str, to_currency: str) -> str:
    """Convert between currencies using live exchange rates (no API key needed).
    Common codes: USD, EUR, GBP, INR, JPY, AUD, CAD, CNY, SGD, AED
    Example: amount=100, from_currency='USD', to_currency='INR'
    """
    try:
        import requests
        r = requests.get(
            f"https://open.er-api.com/v6/latest/{from_currency.upper()}",
            timeout=5
        )
        data = r.json()
        if data.get("result") != "success":
            return "Could not fetch exchange rates."
        rates = data["rates"]
        to = to_currency.upper()
        if to not in rates:
            return f"Unknown currency code: {to_currency}"
        result = amount * rates[to]
        return (
            f"{amount} {from_currency.upper()} = {result:.2f} {to}\n"
            f"Rate: 1 {from_currency.upper()} = {rates[to]:.4f} {to}"
        )
    except Exception as e:
        return f"Currency error: {str(e)}"