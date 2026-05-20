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
    "temperature": 0,
}

# -----------------------------
# TOOL FUNCTION
# -----------------------------
def calculator(a: int, b: int, operation: str):
    if operation == "add":
        return a + b

    elif operation == "subtract":
        return a - b

    elif operation == "multiply":
        return a * b

    elif operation == "divide":
        if b == 0:
            return "Cannot divide by zero"
        return a / b

    return "Invalid operation"

# -----------------------------
# ASSISTANT AGENT
# -----------------------------
assistant = AssistantAgent(
    name="Assistant",
    system_message="""
    You are a helpful AI assistant.
    Use the calculator tool whenever math calculations are needed.
    """,
    llm_config=llm_config
)

# -----------------------------
# USER PROXY
# -----------------------------
user_proxy = UserProxyAgent(
    name="User",
    human_input_mode="ALWAYS",
    code_execution_config=False
)

# -----------------------------
# REGISTER TOOL
# -----------------------------
user_proxy.register_for_execution(name="calculator")(calculator)

assistant.register_for_llm(
    name="calculator",
    description="A simple calculator function"
)(calculator)

# -----------------------------
# START CHAT
# -----------------------------
user_proxy.initiate_chat(
    assistant,
    message="What is 25 multiplied by 16?"
)