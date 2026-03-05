def clean_selected_symbols(selected_symbols: object) -> list[dict[str, str]]:
    if not isinstance(selected_symbols, list):
        return []

    cleaned_symbols: list[dict[str, str]] = []
    for row in selected_symbols:
        if not isinstance(row, dict):
            continue
        symbol = str(row.get("symbol", "")).strip()
        typ = str(row.get("type", "")).strip()
        if symbol and typ:
            cleaned_symbols.append({"symbol": symbol, "type": typ})
    return cleaned_symbols


def extract_symbol_names(selected_symbols: object) -> list[str]:
    if not isinstance(selected_symbols, list):
        return []

    symbol_names: list[str] = []
    for row in selected_symbols:
        if not isinstance(row, dict):
            continue
        symbol = str(row.get("symbol", "")).strip()
        if symbol:
            symbol_names.append(symbol)
    return symbol_names
