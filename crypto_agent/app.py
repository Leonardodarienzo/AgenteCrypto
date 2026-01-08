import streamlit as st
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage
import os

# Configurazione della pagina
st.set_page_config(page_title="AI Crypto Personal Advisor", page_icon="👤", layout="wide")

# 1. INIZIALIZZAZIONE MEMORIA (Capitolo 6, pag. 301)
# Manteniamo la cronologia dei messaggi nella sessione di Streamlit
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# --- SIDEBAR: PROFILO UTENTE E CHIAVI ---
with st.sidebar:
    st.header("🔑 Configurazione")
    api_key = st.text_input("Groq API Key", type="password")
    
    st.divider()
    
    st.header("👤 Il Tuo Profilo")
    st.info("Questi dati definiscono il CONTESTO dell'AI (Pag. 255)")
    eta = st.number_input("Età", min_value=18, max_value=100, value=25)
    professione = st.text_input("Professione", value="Studente / Lavoratore")
    risparmio = st.number_input("Risparmio mensile (€)", min_value=0, value=50)
    obiettivo = st.selectbox("Obiettivo", ["Crescita capitale", "Entrata passiva", "Speculazione pura"])
    
    st.divider()
    
    if st.button("Pulisci Chat"):
        st.session_state.chat_history = []
        st.rerun()

# Titolo principale
st.title("📈 AI Advisor Personalizzato")
st.subheader(f"Consulenza per: {professione} ({eta} anni)")

# 2. VISUALIZZAZIONE CRONOLOGIA CHAT
for message in st.session_state.chat_history:
    if isinstance(message, HumanMessage):
        with st.chat_message("Human"):
            st.markdown(message.content)
    elif isinstance(message, AIMessage):
        with st.chat_message("AI"):
            st.markdown(message.content)

# 3. LOGICA DI DIALOGO (INTERAZIONE)
user_input = st.chat_input("Chiedi un consiglio o approfondisci l'analisi...")

if user_input:
    if not api_key:
        st.error("Inserisci la Groq API Key nella sidebar!")
    else:
        # Mostra messaggio utente
        with st.chat_message("Human"):
            st.markdown(user_input)
        
        # Aggiungi alla memoria
        st.session_state.chat_history.append(HumanMessage(content=user_input))

        try:
            with st.spinner("L'AI sta analizzando il tuo profilo..."):
                # Inizializza il modello aggiornato al 2026
                llm = ChatGroq(model_name="llama-3.3-70b-versatile", groq_api_key=api_key)
                
                # COSTRUZIONE DEL PROMPT CONTESTUALE (Capitolo 6, pag. 255)
                prompt = ChatPromptTemplate.from_messages([
                    ("system", f"""Sei un consulente finanziario AI specializzato in Criptovalute.
                    Il tuo compito è dare consigli basati ESCLUSIVAMENTE sul profilo dell'utente:
                    - Età: {eta} anni
                    - Professione: {professione}
                    - Risparmio mensile: {risparmio}€
                    - Obiettivo: {obiettivo}
                    - Budget attuale: 100€
                    
                    REGOLE:
                    1. Se l'utente è giovane (sotto i 30), puoi suggerire strategie leggermente più audaci.
                    2. Se l'utente ha poco risparmio mensile, dai priorità alla sicurezza.
                    3. Mantieni un tono professionale ma amichevole.
                    4. Rispondi SEMPRE in italiano e fai riferimento ai dati del profilo se pertinente."""),
                    MessagesPlaceholder(variable_name="history"),
                    ("human", "{input}")
                ])
                
                # Catena di esecuzione
                chain = prompt | llm
                
                # Invocazione con memoria (history)
                response = chain.invoke({
                    "input": user_input,
                    "history": st.session_state.chat_history[:-1]
                })
                
                # Mostra risposta AI
                with st.chat_message("AI"):
                    st.markdown(response.content)
                
                # Aggiungi risposta alla memoria
                st.session_state.chat_history.append(AIMessage(content=response.content))

        except Exception as e:
            st.error(f"Errore tecnico: {e}")