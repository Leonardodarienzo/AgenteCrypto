import streamlit as st
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage
import json
import os

st.set_page_config(page_title="Crypto Strategy Advisor", page_icon="🏦", layout="wide")

# 1. GESTIONE DELLO STATO (Solo in memoria RAM, si azzera alla chiusura)
if "profile" not in st.session_state:
    st.session_state.profile = {
        "eta": None,
        "professione": None,
        "budget": None,
        "rischio": None,
        "obiettivo": None
    }
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# --- FUNZIONE ESTRAZIONE DATI (Hidden Observer - Pag. 271) ---
def extract_facts(text, api_key):
    llm = ChatGroq(model_name="llama-3.3-70b-versatile", groq_api_key=api_key)
    extract_prompt = ChatPromptTemplate.from_template("""
    Estrai dati dal messaggio dell'utente in JSON. 
    Campi: 'eta', 'professione', 'budget', 'rischio', 'obiettivo'.
    Usa null se non trovi nulla. Non inventare dati.
    Messaggio: {input}
    """)
    chain = extract_prompt | llm
    try:
        response = chain.invoke({"input": text})
        json_str = response.content.strip().replace('```json', '').replace('```', '')
        new_data = json.loads(json_str)
        # Aggiorniamo il profilo permanente della sessione
        for key in st.session_state.profile:
            if new_data.get(key) is not None:
                st.session_state.profile[key] = new_data[key]
    except:
        pass

# --- SIDEBAR: L'ARCHIVIO DEI FATTI ---
with st.sidebar:
    st.header("⚙️ Configurazione")
    api_key = st.text_input("Groq API Key", type="password")
    
    st.divider()
    
    st.header("📊 Dati Raccolti")
    # Calcolo completezza (5 campi totali)
    filled = sum(1 for v in st.session_state.profile.values() if v is not None)
    progress = filled / 5
    st.progress(progress)
    st.write(f"Conoscenza Utente: **{progress*100:.0f}%**")
    
    # Mostriamo cosa sappiamo "sotto il cofano"
    st.write(f"📅 **Eta:** {st.session_state.profile['eta'] or '???'}")
    st.write(f"💼 **Lavoro:** {st.session_state.profile['professione'] or '???'}")
    st.write(f"💰 **Budget:** {st.session_state.profile['budget'] or '???'}")
    st.write(f"⚖️ **Rischio:** {st.session_state.profile['rischio'] or '???'}")
    st.write(f"🎯 **Target:** {st.session_state.profile['obiettivo'] or '???'}")
    
    st.divider()
    
    if st.button("🗑️ Nuova Chat (Reset Dialogo)"):
        # Cancelliamo SOLO la chat, non il profilo
        st.session_state.chat_history = []
        st.rerun()

st.title("🏦 AI Advisor: Strategia basata su Fatti")

# 2. VISUALIZZAZIONE CHAT
if not st.session_state.chat_history:
    with st.chat_message("AI"):
        st.write("Buongiorno. Sono pronto ad analizzare la tua situazione. Forniscimi i tuoi dati per sbloccare la strategia d'investimento.")

for message in st.session_state.chat_history:
    role = "Human" if isinstance(message, HumanMessage) else "AI"
    with st.chat_message(role):
        st.markdown(message.content)

# 3. INTERAZIONE
user_input = st.chat_input("Inserisci informazioni o chiedi la strategia...")

if user_input:
    if not api_key:
        st.error("Inserisci la chiave API!")
    else:
        # STEP 1: Aggiorna i dati nella sidebar (Persistente nel browser)
        extract_facts(user_input, api_key)
        
        # STEP 2: Mostra messaggio
        with st.chat_message("Human"):
            st.markdown(user_input)
        st.session_state.chat_history.append(HumanMessage(content=user_input))

        try:
            with st.spinner("Analisi dei dati..."):
                # Prova a usare questo modello che è il più stabile in assoluto su Groq
                llm = ChatGroq(model_name="llama3-70b-8192", groq_api_key=api_key)
                
                # SOGLIA 80%
                ready = "SI" if filled >= 4 else "NO"
                profile_ctx = "\n".join([f"- {k}: {v}" for k,v in st.session_state.profile.items() if v is not None])

                prompt = ChatPromptTemplate.from_messages([
                    ("system", f"""Sei un consulente finanziario rigoroso.
                    FATTI UTENTE: {profile_ctx if profile_ctx else 'Nessuno'}
                    SOGLIA STRATEGIA (80%): {ready}.
                    Rispondi sempre in italiano."""),
                    MessagesPlaceholder(variable_name="history"),
                    ("human", "{input}")
                ])
                
                chain = prompt | llm
                response = chain.invoke({"input": user_input, "history": st.session_state.chat_history[:-1]})
                
                with st.chat_message("AI"):
                    st.markdown(response.content)
                st.session_state.chat_history.append(AIMessage(content=response.content))
                st.rerun()

        except Exception as e:
            # QUESTO TI MOSTRERÀ IL VERO ERRORE NELL'APP
            st.error(f"Errore Tecnico: {e}")