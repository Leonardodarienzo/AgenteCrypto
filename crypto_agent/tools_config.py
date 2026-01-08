import yfinance as yf
from langchain_tavily import TavilySearch

# TOOL 1: Dati storici/reali (Tabular Data RAG - Pag. 274)
def get_market_data(symbol: str):
    """Ottiene i prezzi degli ultimi 7 giorni. Usa simboli come BTC-USD o AAPL."""
    try:
        ticker = yf.Ticker(symbol)
        data = ticker.history(period="7d")
        if data.empty:
            return f"Nessun dato trovato per il simbolo {symbol}."
        return data.tail(3).to_string()
    except Exception as e:
        return f"Errore nel recupero dati per {symbol}: {e}"

# TOOL 2: Ricerca Web (Knowledge Augmentation - Pag. 279)
def get_search_tool(api_key):
    """Inizializza il motore di ricerca news."""
    return TavilySearch(tavily_api_key=api_key, max_results=3)