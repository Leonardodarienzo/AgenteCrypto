def test_imports_2026():
    print("--- Verifica Architettura Agente 2026 ---")
    try:
        from langchain_classic.agents import AgentExecutor, create_react_agent
        print("✅ Successo: create_react_agent trovato in langchain-classic")
        from langchain_groq import ChatGroq
        print("✅ Successo: ChatGroq caricato")
        print("\n🚀 AMBIENTE PRONTO PER IL CAPITOLO 6!")
    except ImportError as e:
        print(f"❌ Errore: {e}")
        print("💡 Esegui: pip install langchain-classic langchain-groq")

if __name__ == "__main__":
    test_imports_2026()