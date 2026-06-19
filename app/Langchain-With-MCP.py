"""MCP server exposing the LangChain + Anthropic Claude services as MCP tools.

Follows the LangChain docs pattern for custom MCP servers (FastMCP):
https://docs.langchain.com/oss/python/langchain/mcp#custom-servers

Run the server (stdio transport, for local clients):
    python app/Langchain-With-MCP.py

Consume from a LangChain agent with langchain-mcp-adapters:
    from langchain_mcp_adapters.client import MultiServerMCPClient

    client = MultiServerMCPClient(
        {
            "portfolio": {
                "transport": "stdio",
                "command": "python",
                "args": ["app/Langchain-With-MCP.py"],
            }
        }
    )
    tools = await client.get_tools()
"""

import logging
import os

from dotenv import load_dotenv
from fastmcp import FastMCP
from langchain_anthropic import ChatAnthropic
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import Runnable

load_dotenv()

# stdio transport reserves stdout for the MCP protocol — logging goes to stderr.
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_NAME: str = "claude-opus-4-8"
MAX_TOKENS: int = 16000

mcp = FastMCP("LangChain Portfolio Services")

_chain: Runnable | None = None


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


def get_chain() -> Runnable:
    """Build the LangChain chain once and reuse it across tool calls.

    Returns:
        Runnable chain accepting {"topic": str, "question": str} and
        returning the model's answer as a string.
    """
    global _chain
    if _chain is None:
        _chain = create_prompt_template() | create_llm() | StrOutputParser()
        logger.info("LangChain chain initialized | model=%s", MODEL_NAME)
    return _chain


@mcp.tool()
async def ask_financial_analyst(topic: str, question: str) -> str:
    """Ask the financial analyst chain a question about Indian equity markets.

    Args:
        topic: Subject area, e.g. "Dividends", "Corporate Actions", "Sector analysis".
        question: The question to answer.

    Returns:
        The analyst's answer as plain text.
    """
    logger.info("Tool ask_financial_analyst invoked | topic=%s", topic)
    answer: str = await get_chain().ainvoke({"topic": topic, "question": question})
    logger.info("Tool ask_financial_analyst complete | response_length=%d", len(answer))
    return answer


@mcp.tool()
async def explain_corporate_action(purpose_text: str) -> str:
    """Explain a raw PURPOSE string from the Corporate-Action.csv data.

    Args:
        purpose_text: Raw corporate action text, e.g. "DIVIDEND - RS 5 PER SHARE"
            or "BONUS 1:2".

    Returns:
        A plain-language explanation of what the corporate action means for
        a shareholder.
    """
    logger.info("Tool explain_corporate_action invoked")
    answer: str = await get_chain().ainvoke(
        {
            "topic": "Corporate Actions",
            "question": (
                "Explain in plain language what this corporate action means "
                f"for a shareholder, including any ratio or amount: {purpose_text}"
            ),
        }
    )
    return answer


if __name__ == "__main__":
    mcp.run(transport="stdio")
