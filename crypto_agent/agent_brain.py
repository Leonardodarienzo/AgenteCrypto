from langchain_groq import ChatGroq
from langchain_classic.agents import AgentExecutor, create_react_agent 
from langchain_core.tools import Tool 
from langchain_core.prompts import PromptTemplate # Usiamo questo invece dell'hub
from tools_config import get_market_data, get_search_tool

def initialize_investment_agent(groq_api_key, tavily_api_key):
    # Inizializzazione del Brain (Llama 3)
    llm = ChatGroq(model_name="llama3-70b-8192", groq_api_key=groq_api_key)
    
    # Inizializzazione Tools
    search_tool = get_search_tool(tavily_api_key)
    tools = [
        Tool(
            name="MarketData",
            func=get_market_data,
            description="Usa per prezzi reali. Input: simbolo (es. BTC-USD o NVDA)."
        ),
        Tool(
            name="Search",
            func=search_tool.run,
            description="Usa per news e sentiment. Fondamentale per trading breve termine."
        )
    ]

    # DEFINIZIONE MANUALE DEL PROMPT REACT (Pag. 293 del Capitolo 6)
    # Questo è esattamente ciò che l'agente scaricherebbe dall'hub
    template = """Rispondi alla domanda dell'utente nel miglior modo possibile. 
Hai accesso ai seguenti strumenti:

{tools}

Usa rigorosamente il seguente formato:

Question: la domanda a cui devi rispondere
Thought: devi sempre pensare a cosa fare
Action: l'azione da intraprendere, deve essere una di [{tool_names}]
Action Input: l'input per l'azione
Observation: il risultato dell'azione
... (questo ciclo Thought/Action/Action Input/Observation può ripetersi)
Thought: Ora conosco la risposta finale
Final Answer: la risposta finale alla domanda originale

Comincia!

Question: {input}
Thought: {agent_scratchpad}"""

    prompt = PromptTemplate.from_template(template)

    # Creazione dell'agente (Planner - Pag. 282)
    agent = create_react_agent(llm, tools, prompt)
    
    return AgentExecutor(
        agent=agent, 
        tools=tools, 
        verbose=True, 
        handle_parsing_errors=True,
        max_iterations=10
    )