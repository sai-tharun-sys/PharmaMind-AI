from app.services.long_term_memory import (
    save_user_preference,
    get_user_preference
)


# Simulated researcher ID
USER_ID = "researcher-demo-001"


# Define a researcher's preferences
preferences = {
    "answer_style": "concise",
    "response_format": "bullet points",
    "include_citations": True
}


# Step 1: Save preferences
save_user_preference(
    user_id=USER_ID,
    preference_key="research_response_preferences",
    preference_value=preferences
)

print("\nLONG-TERM MEMORY SAVED")
print("=" * 50)

print(preferences)


# Step 2: Simulate a different conversation
THREAD_ID = "nvt204-api-session-002"

print("\nNew conversation:", THREAD_ID)


# Step 3: Retrieve preferences
saved_preferences = get_user_preference(
    user_id=USER_ID,
    preference_key="research_response_preferences"
)


print("\nRETRIEVED LONG-TERM MEMORY")
print("=" * 50)

print(saved_preferences)


# Step 4: Verify stored preferences
if saved_preferences == preferences:

    print("\nLong-term memory verification: PASSED")

else:

    print("\nLong-term memory verification: FAILED")