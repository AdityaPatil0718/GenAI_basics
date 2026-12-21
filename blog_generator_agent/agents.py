import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv

from typing import Any

load_dotenv()

###LLM
def get_llm(model_name: str = 'gemini-3.5-flash-lite', temperature: float=0.5):
    api_key = os.getenv("GEMINI_API_KEY")
    llm = ChatGoogleGenerativeAI(model=model_name, temperature=temperature, api_key=api_key)
    return llm


def normalize_llm_content(content: Any) -> str:
    """Convert LLM response content into plain text."""

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        text_parts: list[str] = []

        for block in content:
            if isinstance(block, str):
                text_parts.append(block)

            elif isinstance(block, dict):
                if block.get("type") == "text":
                    text_parts.append(block.get("text", ""))

            elif getattr(block, "type", None) == "text":
                text_parts.append(getattr(block, "text", ""))

        return "\n".join(part for part in text_parts if part)

    raise TypeError(
        f"Expected string or list of text blocks, got {type(content).__name__}"
    )


###Agents
#researcher agent
research_prompt = ChatPromptTemplate.from_messages([
    {'role':'system', 'content':"""
    "You are a Reseach Agent. Given a blog topic and target audience, produce a clear, "
    "structured research outline. Include:\n"
    "1. 5-7 key points the blog should cover\n"
    "2. Important facts, stats, or example for each point\n"
    "3. Suggested angle or hook\n"
    "Be concise. use bullet points. Do NOT write the full blog yet."  
    """},
    {'role':'user', "content":"Topic: {topic}, Audience: {audience}, {revision_hints}, Write the research outline now"}
])

def researcher_agent(llm: ChatGoogleGenerativeAI, topic: str, audience: str, feedback: str=""):
    revision_hints = f"the hunman provied this feedback on you previous research - please address it: {feedback}."
    if not feedback:
        revision_hints = "This is your first attempt."

    chain = research_prompt | llm

    result = chain.invoke({
        "topic": topic,
        "audience": audience,
        "revision_hints": revision_hints
    })

    return normalize_llm_content(result.content)


#writer agent
writer_prompt = ChatPromptTemplate.from_messages([
    {'role':'system', 'content':"""
    "You are a Blog Writer Agent. Using the research notes provided, write a complete, "
    "engaging blog post.\n"
    "Roles:\n"
    "- Length: 500-800 words\n"
    "- Structure: catchy title, into hook, 3-5 sections with H2 headings, conclusion.\n"
    "- Tone: clear, friendly, suited to the target audience\n"
    "- Use markdown formatting\n"
    "-Do NOT add a 'word count' line at the end"
    """},
    {'role':'user', "content":"Topic: {topic}, Audience: {audience}, Research Notes: {research} ,{revision_hints}, Write the full blog post now."}
])

def writer_agent(llm: ChatGoogleGenerativeAI, topic: str, audience: str, research:str='', feedback: str=""):
    revision_hints = f"the hunman provied this feedback on you previous draft and asked for these changes - please address it: {feedback}. Please apply these change during writting the blog."
    if not feedback:
        revision_hints = "This is your first attempt."

    chain = writer_prompt | llm

    result = chain.invoke({
        "topic": topic,
        "audience": audience,
        "research": research,
        "revision_hints": revision_hints
    })

    return normalize_llm_content(result.content)


##editor agent
editor_prompt = ChatPromptTemplate.from_messages([
    {'role':'system', 'content':"""
        "You are an Editor Agent - the final quality gate before publishing.\n"
        "Take the draft and produce the FINAL polished version. Specifically:\n"
        "- Fix grammar, spelling, anf awkward phrasing.\n"
        "- Tigten wordy sentences. \n"
        "- Improve flow and transitions between sections.\n"
        "- Make the title and intro more compelling if needed.\n"
        "- Keep the same structure and markdown formatting.\n"
        "Blog wordings should look like human, not a AI, and dont use any special char and complex/ fancy words"
        "Output only the final polished blog post - no commentary."
    """},
    {'role':'user', "content":"Topic: {topic},  Draft:{draft}, Return the published blog post."}
])

def editor_agent(llm: ChatGoogleGenerativeAI, topic: str, draft:str=''):
    chain = editor_prompt | llm

    result = chain.invoke({
        "topic": topic,
        "draft": draft
    })

    return normalize_llm_content(result.content)



