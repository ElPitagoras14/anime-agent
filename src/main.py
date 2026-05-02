from langchain.messages import HumanMessage
from agent.graph import graph

config = {"configurable": {"thread_id": "123"}}

print("Para salir, escribe 'salir'")
while True:
    agent_input = input("> ")
    if agent_input.lower() == "salir":
        break
    result = graph.invoke(
        {
            "messages": [
                HumanMessage(content=agent_input),
            ],
        },
        config,
    )
    print(result["messages"][-1].content)
