"""
LLM Configuration and Initialization for Claude Sonnet.

Sets up the Claude Sonnet model with appropriate parameters
for loan approval decision-making agents.
"""

import os
from langchain_anthropic import ChatAnthropic
from dotenv import load_dotenv

load_dotenv()

# Initialize Claude Sonnet LLM
def get_llm():
    """Initialize and return Claude Sonnet LLM instance."""
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY environment variable not set")

    return ChatAnthropic(
        model="global.anthropic.claude-sonnet-4-6",
        temperature=0.3,  # Lower temperature for consistent decisions
        max_tokens=2000,
        api_key=api_key,
    )


# LLM instance for reuse
llm = get_llm()


# Temperature settings for different use cases
TEMPERATURE_SETTINGS = {
    "analysis": 0.2,  # Very deterministic for risk analysis
    "decision": 0.3,  # Slightly more conservative for decisions
    "reasoning": 0.4,  # Moderate for explanations
    "creative": 0.7,  # Higher for alternative suggestions
}


def get_llm_with_temp(temperature: float):
    """Get LLM instance with specific temperature."""
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise ValueError("ANTHROPIC_API_KEY environment variable not set")

    return ChatAnthropic(
        model="global.anthropic.claude-sonnet-4-6",
        temperature=temperature,
        max_tokens=2000,
        api_key=api_key,
    )
