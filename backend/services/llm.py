import logging

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI

from config import (
    GEMINI_MODEL,
    GROQ_API_KEY,
    GROQ_MODEL,
    ZAI_API_KEY,
    ZAI_BASE_URL,
    ZAI_MODEL,
)

logger = logging.getLogger(__name__)


def get_llm(temperature: float = 0):
    """Build an LLM with automatic fallback: Z.AI (GLM) -> Gemini -> Groq.

    If the primary provider fails (rate limit, network error, auth issue, etc.),
    LangChain's with_fallbacks transparently retries with the next provider.
    """
    primary = ChatOpenAI(
        model=ZAI_MODEL,
        temperature=temperature,
        api_key=ZAI_API_KEY,
        base_url=ZAI_BASE_URL,
    )
    fallback_gemini = ChatGoogleGenerativeAI(
        model=GEMINI_MODEL,
        temperature=temperature,
    )
    fallback_groq = ChatGroq(
        model=GROQ_MODEL,
        temperature=temperature,
        api_key=GROQ_API_KEY,
    )

    return primary.with_fallbacks([fallback_gemini, fallback_groq])
