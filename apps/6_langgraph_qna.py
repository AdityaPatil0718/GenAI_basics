from dotenv import load_dotenv
import os
load_dotenv()

from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from pydantic import BaseModel
from langgraph.graph.message import add_messages
from typing import Annotated


class ChatState(BaseModel):
    messages:Annotated[list,add_messages]

llm = ChatGoogleGenerativeAI(
    model='gemini-3.5-flash-lite',
    api_key=os.getenv('GEMINI_API_KEY')
)

def chatBotNode(state:ChatState) -> ChatState:
    res = llm.invoke(state.messages)
    state.messages = [res]
    return state

memory = InMemorySaver()

graph = StateGraph(ChatState)
graph.add_node('ChatBot', chatBotNode)

graph.add_edge(START, 'ChatBot')
graph.add_edge('ChatBot', END)

graph = graph.compile(checkpointer=memory)

while True:
    query = input("Ask: ")
    if query.lower() in ['quit']:
        print('GoodBye')
        break

    res = graph.invoke({'messages':[{'role':'user', 'content':query}]},
                       {'configurable': {'thread_id': '1'}}                       
                       )
    print("AI: ", res['messages'][-1].text)

