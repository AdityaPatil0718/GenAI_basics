from typing import Any
from bedrock_agentcore.runtime import BedrockAgentCoreApp
from agent import agent as search_agent


app = BedrockAgentCoreApp()


@app.entrypoint
def main_function(event:dict, context):
    """Handle incoming AgentCore Runtime requests."""
    prompt = event.get("prompt", "")

    result = search_agent.invoke({
        "messages": [
            {"role": "user", "content": prompt}
        ]
    })

    answer = result["messages"][-1].content
    return {"result": answer}

if __name__ == "__main__":
    app.run()
