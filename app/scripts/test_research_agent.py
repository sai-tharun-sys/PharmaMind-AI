from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from app.agents.research_agent import build_research_agent


DOCUMENT_ID = 7

agent = build_research_agent(DOCUMENT_ID)


# Test two different research questions
TEST_QUESTIONS = [

    (
        "CONCEPTUAL RESEARCH QUESTION",
        "What was the objective of the NVT-204 study "
        "and which laboratory markers were evaluated?"
    ),

    (
        "EXACT KEYWORD SEARCH",
        "Find the exact references to NVT-204 "
        "in the research document."
    )

]


for test_name, question in TEST_QUESTIONS:

    print("\n" + "=" * 65)

    print(test_name)

    print("=" * 65)

    print("\nResearcher Question:")
    print(question)

    # Execute agent
    result = agent.invoke(
        {
            "messages": [
                HumanMessage(content=question)
            ]
        },
        config={
            "recursion_limit": 8
        }
    )

    # Display tool calls and execution
    for message in result["messages"]:

        if isinstance(message, AIMessage) and message.tool_calls:

            for tool_call in message.tool_calls:

                print("\nSelected Tool:")
                print(tool_call["name"])

                print("Tool Arguments:")
                print(tool_call["args"])

        elif isinstance(message, ToolMessage):

            print("\nTool execution completed.")

    # Display final answer
    final_message = result["messages"][-1]

    print("\nFinal Research Answer:")
    print("-" * 50)

    print(final_message.content)