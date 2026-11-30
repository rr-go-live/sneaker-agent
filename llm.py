import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# Load environment variables from a local .env file before constructing the
# client. This must run before ChatGoogleGenerativeAI() so GOOGLE_API_KEY is
# present in the environment. override=True makes the .env file authoritative
# even if a stale GOOGLE_API_KEY is already exported in the shell that launched
# the server — without it, an old exported key would silently win over the
# correct value in .env. .env is gitignored, so it never reaches a deployment
# where platform-injected env vars should take precedence.
load_dotenv(override=True)

# Model choice: Gemini 3.5 Flash. The prompts are short and structured, so the
# fast/cheap Flash tier is enough. gemini-2.5-flash was retired by Google (the
# API now returns 404), and in a live probe gemini-3.7-flash and 3.8-flash both
# timed out with 504s while 3.5-flash answered in under 2s.
# A specific version is pinned rather than the "gemini-flash-latest" alias so a
# silent upstream change can't shift eval scores. Override with GEMINI_MODEL
# when Google retires this one too — no code change needed.
DEFAULT_MODEL = "gemini-3.5-flash"

# temperature=0 gives consistent output.
llm = ChatGoogleGenerativeAI(
    model=os.environ.get("GEMINI_MODEL", DEFAULT_MODEL),
    temperature=0,
)


def response_text(response):
    """
    Returns a model response's text as a plain string.

    Older Gemini models return message content as a string. Gemini 3.x returns
    a list of content blocks, e.g. [{"type": "text", "text": "ok"}], and may
    mix in non-text blocks such as reasoning. Every agent parses the reply as
    text, so they all read it through this one function.

    Args:
        response: a LangChain message (anything with a .content attribute).

    Returns:
        str: the concatenated text blocks; "" when there is no text.
    """
    content = response.content
    if isinstance(content, str):
        return content

    parts = []
    for block in content:
        if isinstance(block, str):
            parts.append(block)
        elif isinstance(block, dict) and block.get("type") == "text":
            parts.append(block.get("text", ""))
    return "".join(parts)
