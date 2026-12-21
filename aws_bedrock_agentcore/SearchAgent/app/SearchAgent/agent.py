from dotenv import load_dotenv
import os

from langchain.agents import create_agent
from langchain.tools import tool
from langchain_aws import ChatBedrockConverse
from langchain_nimble import NimbleSearchTool

load_dotenv()

nimble_search = NimbleSearchTool(
    max_results=5,
    search_depth="lite",
    api_key=os.getenv("NIMBLE_API_KEY")
)

llm = ChatBedrockConverse(
    model=os.getenv("MODEL"),
    region_name = os.getenv("REGION"),
    api_key=os.getenv("AWS_BEARER_TOKEN_BEDROCK"),
    temperature=0,
    max_tokens=2048,
)

agent = create_agent(
    model=llm,
    tools=[nimble_search],
    system_prompt="""
        You are a search agent, for user question you can call 'search_tool'  tool to get the realtime details from google search.
        and if you not receive the correct details, just say 'I don't found"
    """
)