
from typing import Literal

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt

from state import BlogState
from agents import (
    get_llm,
    researcher_agent,
    writer_agent,
    editor_agent,
)


MAX_REVISION = 3


def researcher_node(state: BlogState) -> dict:
    """Generate or revise the research outline."""
    research = researcher_agent(
        llm=get_llm(),
        topic=state.topic,
        audience=state.audience,
        feedback=state.research_feedback,
    )

    if not isinstance(research, str):
        raise TypeError(
            f"Expected research string, got {type(research).__name__}"
        )

    return {
        "research": research,
        "research_feedback": "",
    }


def human_review_research_node(state: BlogState) -> dict:
    """Request human approval of the research."""

    decision = interrupt({
        "stage": "research_review",
        "research": state.research,
        "instruction": (
            "Reply with approve to continue to writing, "
            "or provide feedback to revise the research."
        ),
    })

    if isinstance(decision, dict):
        action = str(decision.get("action", "approve")).lower()
        feedback = decision.get("feedback", "")

        if action in ("approve", "approved"):
            feedback = ""
    else:
        response = str(decision).strip()
        approved = response.lower() in {
            "approve", "approved", "ok", "yes", "process"
        }
        feedback = "" if approved else response

    return {"research_feedback": feedback}


def writer_node(state: BlogState) -> dict:
    """Generate or revise the blog draft."""

    draft = writer_agent(
        llm=get_llm(),
        topic=state.topic,
        audience=state.audience,
        research=state.research,
        feedback=state.draft_feedback,
    )

    if not isinstance(draft, str):
        raise TypeError(
            f"Expected draft string, got {type(draft).__name__}"
        )

    return {
        "draft": draft,
        "draft_feedback": "",
    }


def human_review_draft_node(state: BlogState) -> dict:
    """Request human approval of the draft."""

    decision = interrupt({
        "stage": "draft_review",
        "draft": state.draft,
        "instruction": (
            "Reply with approve to send the draft to the editor, "
            "or provide feedback to revise the draft."
        ),
    })

    if isinstance(decision, dict):
        action = str(decision.get("action", "approve")).lower()
        feedback = decision.get("feedback", "")

        if action in ("approve", "approved"):
            feedback = ""
    else:
        response = str(decision).strip()
        approved = response.lower() in {
            "approve", "approved", "ok", "yes", "process"
        }
        feedback = "" if approved else response

    return {
        "draft_feedback": feedback,
        "revision_count": (
            state.revision_count + 1
            if feedback
            else state.revision_count
        ),
    }


def editor_node(state: BlogState) -> dict:
    """Produce the final polished blog."""

    final_blog = editor_agent(
        llm=get_llm(),
        topic=state.topic,
        draft=state.draft,
    )

    return {"final_blog": final_blog}


# Conditional routing

def route_after_research_review(
    state: BlogState,
) -> Literal["research", "writer"]:
    if state.research_feedback:
        return "research"

    return "writer"


def route_after_draft_review(
    state: BlogState,
) -> Literal["edit", "writer"]:
    if (
        state.draft_feedback
        and state.revision_count < MAX_REVISION
    ):
        return "writer"

    return "edit"


# Build graph

def build_blog_graph():
    builder = StateGraph(BlogState)

    builder.add_node("research", researcher_node)
    builder.add_node("review_research", human_review_research_node)
    builder.add_node("writer", writer_node)
    builder.add_node("review_draft", human_review_draft_node)
    builder.add_node("edit", editor_node)

    builder.add_edge(START, "research")

    builder.add_edge("research", "review_research")

    builder.add_conditional_edges(
        "review_research",
        route_after_research_review,
        {
            "research": "research",
            "writer": "writer",
        },
    )

    builder.add_edge("writer", "review_draft")

    builder.add_conditional_edges(
        "review_draft",
        route_after_draft_review,
        {
            "writer": "writer",
            "edit": "edit",
        },
    )

    builder.add_edge("edit", END)

    return builder.compile(
        checkpointer=InMemorySaver()
    )
