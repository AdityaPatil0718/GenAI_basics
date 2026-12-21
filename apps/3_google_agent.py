from dotenv import load_dotenv
import os

from langchain_community.utilities import GoogleSerperAPIWrapper
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from langgraph.checkpoint.memory import MemorySaver
import streamlit as st

load_dotenv()

@st.cache_resource
def get_agent():

    llm = ChatGoogleGenerativeAI(
        model='gemini-3.5-flash-lite',
        api_key=os.getenv("GEMINI_API_KEY")
    )
    search = GoogleSerperAPIWrapper()
    memory = MemorySaver()

    return create_agent(
        model = llm,
        tools=[search.run],
        checkpointer=memory,
        system_prompt="You are a agent and can seach for any question on google."
    )

agent = get_agent()

st.title("Google Agent!")
st.markdown("Google Agent using Langchain, google serper and streamlit")

# if "history" not in st.session_state:
#     st.session_state.history = []

if "preview" not in st.session_state:
    st.session_state.preview=[]

for message in st.session_state.preview:
    role=message['role']
    content = message['content']

    st.chat_message(role).markdown(content)

query = st.chat_input("Ask anything?")

if query:
    # st.session_state.history.append({'role':'user', 'content': query})
    st.session_state.preview.append({'role':'user', 'content':query})
    st.chat_message("user").markdown(query)

    response = agent.invoke(
        {"messages":[{'role':"user", "content":query}]},
        {'configurable': {'thread_id':'1'}},
        )
    # st.session_state.history.append({'role':'ai', 'content':response['messages'][-1].text})
    st.session_state.preview.append({'role':'ai', 'content':response['messages'][-1].text})
    st.chat_message("ai").markdown(response['messages'][-1].text)
    