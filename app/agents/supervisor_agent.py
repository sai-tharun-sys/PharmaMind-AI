import re

from typing import TypedDict

from langchain_core.messages import HumanMessage, ToolMessage

from langgraph.graph import StateGraph, START, END

from langgraph.types import interrupt

from app.agents.research_agent import build_research_agent

from app.agents.review_agent import review_research_answer


# =====================================================
# STEP 1: DEFINE SHARED SUPERVISOR STATE
# =====================================================

class SupervisorState(TypedDict):

    question: str

    document_id: int

    thread_id: str

    answer: str

    context: str

    retrieved_chunk_ids: list

    review_report: dict

    final_status: str

    human_decision: str

    reviewer_comment: str


# =====================================================
# STEP 2: EXTRACT READABLE MESSAGE CONTENT
# =====================================================

def extract_message_text(content):

    if isinstance(content, str):

        return content

    if isinstance(content, list):

        text_parts = []

        for block in content:

            if isinstance(block, dict):

                if block.get("type") in (
                    "text",
                    "output_text"
                ):

                    text = block.get("text")

                    if isinstance(text, str):

                        text_parts.append(text)

            elif hasattr(block, "text"):

                text_parts.append(block.text)

        return "\n".join(text_parts)

    return str(content)


# =====================================================
# STEP 3: BUILD SUPERVISOR AGENT
# =====================================================

def build_supervisor_agent(
    document_id: int,
    checkpointer,
    store,
    user_id: str
):

    research_agent = build_research_agent(
        document_id=document_id,
        checkpointer=checkpointer,
        store=store,
        user_id=user_id
    )

    print("\nSupervisor Agent initialized.")

    # =================================================
    # STEP 4: RESEARCH SPECIALIST NODE
    # =================================================

    def research_specialist_node(state: SupervisorState):

        print("\n========== RESEARCH SPECIALIST ==========")

        question = state["question"]

        thread_id = state["thread_id"]

        print("Research Question:", question)

        # Keep the nested Research Agent checkpoint
        # separate from the Supervisor checkpoint.

        research_thread_id = f"{thread_id}:research"

        config = {
            "configurable": {
                "thread_id": research_thread_id
            }
        }

        result = research_agent.invoke(
            {
                "messages": [
                    HumanMessage(content=question)
                ]
            },
            config=config
        )

        messages = result.get("messages", [])

        if not messages:

            raise RuntimeError(
                "Research Agent returned no messages."
            )

        final_message = messages[-1]

        answer = extract_message_text(
            final_message.content
        )

        tool_context = []

        for message in messages:

            if isinstance(message, ToolMessage):

                tool_text = extract_message_text(
                    message.content
                )

                tool_context.append(tool_text)

        context = "\n\n".join(tool_context)

        chunk_matches = re.findall(
            r"\[chunk_id:(\d+)\]",
            context
        )

        retrieved_chunk_ids = list(
            dict.fromkeys(
                int(chunk_id)
                for chunk_id in chunk_matches
            )
        )

        print("\nResearch completed.")

        print(
            "Retrieved chunk IDs:",
            retrieved_chunk_ids
        )

        return {
            "answer": answer,
            "context": context,
            "retrieved_chunk_ids": retrieved_chunk_ids
        }

    # =================================================
    # STEP 5: REVIEW SPECIALIST NODE
    # =================================================

    def review_specialist_node(state: SupervisorState):

        print("\n========== REVIEW SPECIALIST ==========")

        question = state["question"]

        answer = state["answer"]

        context = state["context"]

        retrieved_chunk_ids = state["retrieved_chunk_ids"]

        if not context or not retrieved_chunk_ids:

            review_report = {
                "review_status": "HUMAN_REVIEW_REQUIRED",
                "human_review_required": True,
                "review_reason": (
                    "No retrieved document evidence was available "
                    "for independent review."
                )
            }

        else:

            review_report = review_research_answer(
                question=question,
                answer=answer,
                context=context,
                retrieved_chunk_ids=retrieved_chunk_ids
            )

        return {
            "review_report": review_report
        }

    # =================================================
    # STEP 6: CONDITIONAL ROUTING
    # =================================================

    def route_after_review(state: SupervisorState):

        review_status = state["review_report"].get(
            "review_status"
        )

        if review_status == "APPROVED":

            print("\nSupervisor Decision: APPROVED")

            return "approved"

        print(
            "\nSupervisor Decision: HUMAN REVIEW REQUIRED"
        )

        return "human_review"

    # =================================================
    # STEP 7: AUTOMATIC APPROVAL NODE
    # =================================================

    def approved_node(state: SupervisorState):

        print("\nResearch answer approved automatically.")

        return {
            "final_status": "APPROVED",
            "human_decision": "NOT_REQUIRED",
            "reviewer_comment": ""
        }

    # =================================================
    # STEP 8: HUMAN REVIEW NODE
    # =================================================

    def human_review_node(state: SupervisorState):

        print("\n========== HUMAN APPROVAL REQUIRED ==========")

        # Pause execution and request a human decision.
        # LangGraph saves the workflow checkpoint.

        human_response = interrupt({

            "message": "Human approval is required.",

            "question": state["question"],

            "answer": state["answer"],

            "review_report": state["review_report"],

            "retrieved_chunk_ids": state["retrieved_chunk_ids"],

            "allowed_decisions": [
                "APPROVED",
                "REJECTED"
            ]
        })

        # The workflow resumes here after a human responds.

        if not isinstance(human_response, dict):

            raise ValueError(
                "Human response must be a dictionary."
            )

        decision = str(
            human_response.get("decision", "")
        ).strip().upper()

        reviewer_comment = str(
            human_response.get("comment", "")
        ).strip()

        if decision not in ("APPROVED", "REJECTED"):

            raise ValueError(
                "Decision must be APPROVED or REJECTED."
            )

        print("\nHuman Decision:", decision)

        print("Reviewer Comment:", reviewer_comment)

        return {
            "final_status": decision,
            "human_decision": decision,
            "reviewer_comment": reviewer_comment
        }

    # =================================================
    # STEP 9: CREATE SUPERVISOR WORKFLOW
    # =================================================

    workflow = StateGraph(SupervisorState)

    workflow.add_node(
        "research_specialist",
        research_specialist_node
    )

    workflow.add_node(
        "review_specialist",
        review_specialist_node
    )

    workflow.add_node(
        "approved",
        approved_node
    )

    workflow.add_node(
        "human_review",
        human_review_node
    )

    # =================================================
    # STEP 10: CONNECT WORKFLOW
    # =================================================

    workflow.add_edge(
        START,
        "research_specialist"
    )

    workflow.add_edge(
        "research_specialist",
        "review_specialist"
    )

    workflow.add_conditional_edges(
        "review_specialist",
        route_after_review,
        {
            "approved": "approved",
            "human_review": "human_review"
        }
    )

    workflow.add_edge(
        "approved",
        END
    )

    workflow.add_edge(
        "human_review",
        END
    )

    # =================================================
    # STEP 11: COMPILE WITH CHECKPOINTING
    # =================================================

    supervisor = workflow.compile(
        checkpointer=checkpointer
    )

    print("\nSupervisor Agent compiled with checkpointing.")

    return supervisor