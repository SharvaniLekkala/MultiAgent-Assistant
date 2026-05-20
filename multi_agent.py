from dotenv import load_dotenv
import os
from autogen import AssistantAgent, UserProxyAgent

# Load environment variables
load_dotenv()

# Get Groq API key
groq_api_key = os.getenv("GROQ_API_KEY")

# LLM configuration
llm_config = {
    "config_list": [
        {
            "model": "llama-3.1-8b-instant",
            "api_key": groq_api_key,
            "base_url": "https://api.groq.com/openai/v1",
            "price": [0, 0]
        }
    ],
    "temperature": 0.7,
}

# Planner Agent
planner = AssistantAgent(
    name="Planner",
    system_message="""
    You are a planning agent.
    Your job is to break problems into clear steps.
    """,
    llm_config=llm_config
)

# Research Agent
researcher = AssistantAgent(
    name="Researcher",
    system_message="""
    You are a research agent.
    Your job is to provide detailed explanations.
    """,
    llm_config=llm_config
)

# User Proxy
user_proxy = UserProxyAgent(
    name="User",
    code_execution_config=False
)

# Start conversation
user_proxy.initiate_chat(
    planner,
    message="""
    Explain how AI agents work.
    Then let the researcher provide detailed explanation.
    """,
    max_turns=2
)