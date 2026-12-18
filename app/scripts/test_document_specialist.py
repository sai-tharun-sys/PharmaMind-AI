from app.agents.document_specialist import document_specialist_graph


# STEP 1: Define initial state
initial_state = {
    "document_id": 6,

    "document_name": "",
    "document_type": "",
    "research_project": "",
    "processing_status": "",
    "created_at": None,
    "file_size": 0,
    "total_chunks": 0,

    "error": ""
}


# STEP 2: Execute Document Specialist
print("\n========== PHARMAMIND DOCUMENT SPECIALIST ==========")

result = document_specialist_graph.invoke(initial_state)


# STEP 3: Display results
print("\n========== DOCUMENT DETAILS ==========")

print("\nDocument ID:")
print(result["document_id"])

print("\nDocument Name:")
print(result["document_name"])

print("\nDocument Type:")
print(result["document_type"])

print("\nResearch Project:")
print(result["research_project"])

print("\nProcessing Status:")
print(result["processing_status"])

print("\nCreated At:")
print(result["created_at"])

print("\nFile Size:")
print(result["file_size"], "bytes")

print("\nTotal Chunks:")
print(result["total_chunks"])

print("\nError:")
print(result["error"])