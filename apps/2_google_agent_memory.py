from dotenv import load_dotenv
import os

load_dotenv()

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.utilities import GoogleSerperAPIWrapper
from langchain.agents import create_agent
from langgraph.checkpoint.memory import MemorySaver
import streamlit as st

llm = ChatGoogleGenerativeAI(
    model='gemini-3.5-flash-lite',
    api_key=os.getenv("GEMINI_API_KEY"),
    streaming = True,
)
search = GoogleSerperAPIWrapper()
tools=[search.run]

st.title("Google Chat Bot")
st.subheader("chatbot with memory")

if "memory" not in st.session_state:
    st.session_state.memory = MemorySaver()
    st.session_state.history = []

agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt="You are a amazing ai agent and can search on gooogle as well",
    checkpointer=st.session_state.memory
)

for message in st.session_state.history:
    role = message['role']
    content = message['content']
    st.chat_message(role).markdown(content)

query = st.chat_input("Ask anything: ")
if query:
    st.chat_message('user').markdown(query)
    st.session_state.history.append({'role':"user", "content":query})

    response = agent.stream(
        {'messages':[{'role':"user", "content":query}]},
        {"configurable": {'thread_id':'1'}},
        stream_mode='messages' 
    )
    
    ai_container = st.chat_message('ai')
    with ai_container:
        space = st.empty()

        message = ''

        for chunk in response:
            message = message + chunk[0].text
            space.write(message)

        st.session_state.history.append({'role':"ai", "content":message})

    # answer=response['messages'][-1].text
    # st.chat_message("ai").markdown(answer)
    # st.session_state.history.append({'role':"ai", "content":answer})