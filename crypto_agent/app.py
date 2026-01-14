import streamlit as st
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage
import json
import os
import sys

# Forza UTF-8 per evitare errori di codifica
if sys.stdout.encoding != 'utf-8':
    os.environ['PYTHONIOENCODING'] = 'utf-8'

st.set_page_config(page_title="AI Financial Advisor", page_icon="🏦", layout="wide")

# 1. GESTIONE DELLO STATO (Solo RAM, si azzera alla chiusura)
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

# --- FUNZIONE ESTRAZIONE (Usa Llama 3.1 8B per velocità e rate limit) ---
def extract_facts(text, api_key):
    # Modello leggero per l'estrazione dati
    llm = ChatGroq(model_name="llama-3.1-8b-instant", groq_api_key=api_key)
    extract_prompt = ChatPromptTemplate.from_template("""
    Estrai dati dal messaggio dell'utente in JSON. 
    Campi: 'eta', 'professione', 'budget', 'rischio', 'obiettivo'.
    Usa null se non trovi nulla. Messaggio: {input}
    """)
    chain = extract_prompt | llm
    try:
        response = chain.invoke({"input": text})
        json_str = response.content.strip().replace('```json', '').replace('```', '')
        new_data = json.loads(json_str)
        for key in st.session_state.profile:
            if new_data.get(key) is not None:
                st.session_state.profile[key] = new_data[key]
    except:
        pass

# --- SIDEBAR: ARCHIVIO FATTI PERSISTENTE ---
with st.sidebar:
    st.header("⚙️ Configurazione")
    api_key = st.text_input("Groq API Key", type="password")
    
    st.divider()
    
    st.header("📊 Parametri Analizzati")
    # Calcolo completezza
    filled = sum(1 for v in st.session_state.profile.values() if v is not None)
    progress = filled / 5
    st.progress(progress)
    st.write(f"Completezza Profilo: **{progress*100:.0f}%**")
    
    st.info(f"📅 **Eta:** {st.session_state.profile['eta'] or '???'}")
    st.info(f"💼 **Lavoro:** {st.session_state.profile['professione'] or '???'}")
    st.info(f"💰 **Budget:** {st.session_state.profile['budget'] or '???'}")
    st.info(f"⚖️ **Rischio:** {st.session_state.profile['rischio'] or '???'}")
    st.info(f"🎯 **Target:** {st.session_state.profile['obiettivo'] or '???'}")
    
    st.divider()
    
    if st.button("🗑️ Nuova Chat (Mantieni Fatti)"):
        st.session_state.chat_history = []
        st.rerun()

st.title("🏦 AI Advisor: Strategia basata su Fatti")

# 2. VISUALIZZAZIONE CHAT
if not st.session_state.chat_history:
    with st.chat_message("AI"):
        st.write("Buongiorno. Forniscimi i tuoi dati (Età, Lavoro, Budget, Rischio, Obiettivo) per sbloccare la strategia.")

for message in st.session_state.chat_history:
    role = "Human" if isinstance(message, HumanMessage) else "AI"
    with st.chat_message(role):
        st.markdown(message.content)

# 3. INTERAZIONE
user_input = st.chat_input("Inserisci i tuoi dati...")

if user_input:
    if not api_key:
        st.error("Inserisci la chiave API!")
    else:
        # STEP 1: Aggiorna i dati nella sidebar (Persistente)
        extract_facts(user_input, api_key)
        
        with st.chat_message("Human"):
            st.markdown(user_input)
        st.session_state.chat_history.append(HumanMessage(content=user_input))

        try:
            with st.spinner("Analisi in corso..."):
                # Modello Potente per la consulenza (Successore di llama3-70b)
                llm = ChatGroq(model_name="llama-3.3-70b-versatile", groq_api_key=api_key)
                
                # SOGLIA 80% (4 su 5)
                ready = "SI" if filled >= 4 else "NO"
                profile_ctx = "\n".join([f"- {k}: {v}" for k,v in st.session_state.profile.items() if v is not None])

                prompt = ChatPromptTemplate.from_messages([
                    ("system", f"""Sei un consulente finanziario.
                    FATTI ACQUISITI:
                    {profile_ctx if profile_ctx else 'Nessun dato ancora ricevuto.'}
                    
                    SOGLIA STRATEGIA (80%): {ready}.
                    
                    REGOLE RIGOROSE:
                    1. Se SOGLIA = NO: Non dare mai consigli. Chiedi i dati mancanti tra Eta, Lavoro, Budget, Rischio e Obiettivo.
                    2. Se SOGLIA = SI: Fornisci una strategia d'investimento dettagliata basata sui fatti acquisiti.
                    3. Rispondi sempre in italiano."""),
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
            st.error(f"Errore tecnico 2026: {e}")