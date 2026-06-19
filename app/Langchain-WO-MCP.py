"""LangChain service: prompt templates and chain execution with Anthropic Claude."""

import logging
import os

from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import Runnable

load_dotenv()

logger = logging.getLogger(__name__)

MODEL_NAME: str = "claude-opus-4-8"
MAX_TOKENS: int = 16000


def create_llm(
    model_name: str = MODEL_NAME, max_tokens: int = MAX_TOKENS
) -> ChatAnthropic:
    """Create a ChatAnthropic LLM instance.

    Args:
        model_name: Anthropic model ID to use.
        max_tokens: Maximum tokens to generate in the response.

    Returns:
        Configured ChatAnthropic instance.

    Raises:
        ValueError: If the ANTHROPIC_API_KEY environment variable is not set.
    """
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise ValueError("ANTHROPIC_API_KEY is not set. Add it to your .env file.")
    return ChatAnthropic(model=model_name, max_tokens=max_tokens)


def create_prompt_template() -> ChatPromptTemplate:
    """Create a chat prompt template for portfolio/stock analysis questions.

    Returns:
        ChatPromptTemplate with system and user messages, parameterized by
        `topic` and `question`.
    """
    return ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a financial analyst assistant for an Indian equity "
                "portfolio management app. Use the Indian financial year "
                "(April-March) and Rupee (₹) formatting with Indian comma "
                "separators where relevant. Be concise and factual.",
            ),
            ("human", "Topic: {topic}\n\nQuestion: {question}"),
        ]
    )


def build_chain(llm: ChatAnthropic | None = None) -> Runnable:
    """Compose a LangChain chain: prompt template -> Claude -> string output.

    Args:
        llm: Optional pre-configured ChatAnthropic instance; created if omitted.

    Returns:
        Runnable chain that accepts {"topic": str, "question": str} and
        returns the model's answer as a string.
    """
    prompt = create_prompt_template()
    model = llm or create_llm()
    return prompt | model | StrOutputParser()


def run_chain(topic: str, question: str) -> str:
    """Execute the chain with the given inputs and return the answer.

    Args:
        topic: Subject area for the question (e.g. "Dividends", "Sector analysis").
        question: The question to ask the model.

    Returns:
        The model's response text.
    """
    chain = build_chain()
    logger.info("Invoking LangChain chain | topic=%s", topic)
    answer: str = chain.invoke({"topic": topic, "question": question})
    logger.info("Chain execution complete | response_length=%d", len(answer))
    return answer


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    result = run_chain(
        topic="Corporate Actions",
        question=(
            "What is the difference between ex-date and record date " "for a dividend?"
        ),
    )
    logger.info("Answer:\n%s", result)
