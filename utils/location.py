"""Location normalisation applied at BOTH Chroma write and Chroma read.

Rule: every value stored in Employee.office_location and in
Chroma metadata["location"] MUST be a canonical location string.
Call normalise_location() on any raw user/API input before using it.
"""

from __future__ import annotations

LOCATION_CANONICAL: dict[str, str] = {
    # Mumbai aliases
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "mum": "Mumbai",

    # Bangalore aliases
    "bangalore": "Bangalore",
    "bengaluru": "Bangalore",
    "blr": "Bangalore",

    # Delhi aliases
    "delhi": "Delhi",
    "new delhi": "Delhi",
    "nd": "Delhi",
    "ndls": "Delhi",

    # Hyderabad aliases
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad",
    "secunderabad": "Hyderabad",

    # Chennai aliases
    "chennai": "Chennai",
    "madras": "Chennai",
    "maa": "Chennai",

    # Pune aliases
    "pune": "Pune",
    "poona": "Pune",

    # Kolkata aliases
    "kolkata": "Kolkata",
    "calcutta": "Kolkata",
    "cal": "Kolkata",

    # New York aliases
    "new york": "New York",
    "nyc": "New York",
    "new york city": "New York",
    "ny": "New York",

    # London aliases
    "london": "London",
    "ldn": "London",
    "greater london": "London",

    # Singapore aliases
    "singapore": "Singapore",
    "sgp": "Singapore",
    "sg": "Singapore",
}

# Reverse map: canonical -> Tavily query string
LOCATION_TO_TAVILY_QUERY: dict[str, str] = {
    "Mumbai":    "weather in Mumbai India",
    "Bangalore": "weather in Bangalore India",
    "Delhi":     "weather in New Delhi India",
    "Hyderabad": "weather in Hyderabad India",
    "Chennai":   "weather in Chennai India",
    "Pune":      "weather in Pune India",
    "Kolkata":   "weather in Kolkata India",
    "New York":  "weather in New York USA",
    "London":    "weather in London UK",
    "Singapore": "weather in Singapore",
}


def normalise_location(raw: str) -> str:
    """Return canonical location name. Falls back to title-cased input."""
    if not raw:
        return ""
    key = raw.strip().lower()
    return LOCATION_CANONICAL.get(key, raw.strip().title())


def tavily_weather_query(location: str) -> str:
    """Return the Tavily search query string for a canonical location."""
    canonical = normalise_location(location)
    return LOCATION_TO_TAVILY_QUERY.get(canonical, f"weather in {canonical}")


def is_known_location(raw: str) -> bool:
    canonical = normalise_location(raw)
    return canonical in LOCATION_TO_TAVILY_QUERY
