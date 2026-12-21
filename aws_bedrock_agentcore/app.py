from SearchAgent.app.SearchAgent.agent import agent as search_agent

query = "Address of TajMahal"
res = search_agent.invoke({
    "messages": [{"role":"user", "content":query}]
})

answer = res["messages"][-1].content
print(answer)