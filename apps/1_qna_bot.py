from dotenv import load_dotenv
import os
load_dotenv()

from langchain_google_genai import ChatGoogleGenerativeAI
import streamlit as st


model = ChatGoogleGenerativeAI(
    model = "gemini-3.5-flash-lite",
    api_key = os.getenv("GEMINI_API_KEY"),
)

st.title("🤖 AskBuddy - AI QnA Bot")
st.markdown("My QnA bot with langchain and google gemini!")

if "messages" not in st.session_state:
    st.session_state.messages=[]

for message in st.session_state.messages:
    role=message['role']
    content = message['content']

    st.chat_message(role).markdown(content)

query = st.chat_input("Ask anything?")
if query:
    st.session_state.messages.append({"role":"user", "content":query})
    st.chat_message("user").markdown(query)
    res = model.invoke(query)
    st.chat_message("ai").markdown(res.text)
    st.session_state.messages.append({'role':'ai', 'content':res.text})
# while True:
#     query = input("User: ")

#     if query.lower() in ["quit"]:
#         print("GoodBye 👋")
#         break

#     res = model.invoke(query)
#     print("AI:", res.text, "\n")