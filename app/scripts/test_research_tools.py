from app.agents.research_tools import research_tools


print("\n========== AVAILABLE PHARMAMIND AI TOOLS ==========")

for research_tool in research_tools:

    print("\nTool Name:", research_tool.name)

    print("Tool Description:", research_tool.description)


print("\n========== EXECUTING DOCUMENT SEARCH TOOL ==========")

document_result = research_tools[0].invoke(
    {
        "question": "What are the findings of research report 6?"
    }
)

print("\nTool Result:")
print(document_result)


print("\n========== EXECUTING PHARMAMIND INFORMATION TOOL ==========")

platform_result = research_tools[1].invoke(
    {
        "question": "What is PharmaMind AI?"
    }
)

print("\nTool Result:")
print(platform_result)