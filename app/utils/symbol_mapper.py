def normalize_symbol(symbol: str) -> str:
    """
    Normalizes a stock symbol perfectly for the Yahoo Finance integration.
    - Strips whitespace & uppercases.
    - Preserves '^' prefixes (for indices).
    - Preserves '.' if already containing extension.
    - Appends '.NS' otherwise.
    """
    if not symbol:
        return symbol

    cleaned = symbol.strip().upper()

    if cleaned.startswith("^"):
        return cleaned
    if "." in cleaned:
        return cleaned

    return f"{cleaned}.NS"
