import os
from tools_config import get_market_data

def test_market_tool():
    print("Test Blocco 1 (Market Data)...")
    try:
        res = get_market_data("BTC-USD")
        print(f"✅ Successo! Dati ricevuti:\n{res}")
    except Exception as e:
        print(f"❌ Errore nel Blocco 1: {e}")

if __name__ == "__main__":
    test_market_tool()