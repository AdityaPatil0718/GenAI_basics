from dotenv import load_dotenv
import os
load_dotenv()

from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain.agents import create_agent
from langchain_community.vectorstores import InMemoryVectorStore
from langchain.tools import tool
from langchain_community.document_loaders import PyPDFLoader, PyPDFDirectoryLoader
from langgraph.checkpoint.memory import InMemorySaver
import streamlit as st

##data in st session
if "documents_uploaded" not in st.session_state:
    st.session_state.documents_uploaded = False

if "agent" not in st.session_state:
    st.session_state.agent=None

if "vector_store" not in st.session_state:
    st.session_state.vector_store = None

if "messages" not in st.session_state:
    st.session_state.messages=[]

def process_document(path):
    #Loader PDF
    loader = PyPDFDirectoryLoader(path)
    docs = loader.load()
    print(len(docs))

    #chunking
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = splitter.split_documents(docs)
    print(len(chunks))

    embeddings = GoogleGenerativeAIEmbeddings(
        model='gemini-embedding-2',
        api_key = os.getenv('GEMINI_API_KEY')
    )

    #vector & embeddings
    vector_db = InMemoryVectorStore.from_documents(
        documents=chunks,
        embedding=embeddings
    )

    #Create agent - tool, llm, prompt
    llm = ChatGoogleGenerativeAI(
        model='gemini-3.5-flash-lite',
        api_key=os.getenv('GEMINI_API_KEY'),
        streaming = True
    )

    def retriever_context(query:str):
        """Retriever documents relevant to a query from the knowledge base."""
        context = ""

        docs = vector_db.similarity_search(query=query, k=3)

        for doc in docs:
            context = doc.page_content + "\n"

        return context

    
    System_Prompts = ('''You are a helpful assistant that answers questions using retrieved context.
        My knowledge base consists of the details from the uploaded documents
        ALWAYS use the 'retriever_context' tool for questions requiring external knowledge.
    ''')

    memory = InMemorySaver()

    agent = create_agent(
        model = llm,
        tools=[retriever_context],
        system_prompt=System_Prompts,
        checkpointer=memory
    )

    st.session_state.agent= agent
    st.session_state.vector_store = vector_db
    st.session_state.documents_uploaded = True

# while True:
#     query = input("User: ")

#     response = agent.invoke({"messages":[{'role':'user', 'content':query}]},
#                             {'configurable':{'thread_id':'1'}}
#                             )
#     result = response['messages'][-1].text

#     print("AI: ", result)


### upload UI
import os

if not st.session_state.documents_uploaded:
    uploaded = st.file_uploader(
        label="Select PDF files",
        type=["pdf"],
        accept_multiple_files=True
    )
    if uploaded:
        with st.spinner("Processing..."):
            path = "./doc_files"
            # Create directory if it doesn't exist
            os.makedirs(path, exist_ok=True)
            # Save uploaded PDFs
            for file in uploaded:
                file_path = os.path.join(path, file.name)
                with open(file_path, "wb") as f:
                    f.write(file.getvalue())
            # Process all PDFs in directory
            process_document(path)
            st.rerun()

##chat UI
if st.session_state.documents_uploaded and st.session_state.agent:
    for message in st.session_state.messages:
         role = message.get("role")
         content = message.get("content")
         st.chat_message(role).markdown(content)

    query = st.chat_input("Ask anything to the agent...")

    if query:
        st.session_state.messages.append({'role':'user', 'content':query})
        st.chat_message('user').markdown(query)

        response = st.session_state.agent.stream(
            {"messages":[{'role':'user', 'content':query}]},
            {'configurable':{'thread_id':'1'}},
            stream_mode = 'messages'
            )

        ai_container = st.chat_message('ai')
        with ai_container:
            space = st.empty()

            message = ''

            for chunk in response:
                message = message + chunk[0].text
                space.write(message)
            st.session_state.messages.append({'role':"ai", "content":message})
        # answer = response['messages'][-1].text
        # st.session_state.messages.append({'role':'AI', 'content':answer})
        # st.chat_message("AI").markdown(answer)