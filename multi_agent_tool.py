from dotenv import load_dotenv
import os
import requests

from autogen import (
    AssistantAgent,
    UserProxyAgent,
    GroupChat,
    GroupChatManager
)

# -----------------------------------
# LOAD ENV VARIABLES
# -----------------------------------
load_dotenv()

# API KEYS
groq_api_key = os.getenv("GROQ_API_KEY")
brave_api_key = os.getenv("BRAVE_API_KEY")

# -----------------------------------
# LLM CONFIGURATION
# -----------------------------------
llm_config = {
    "config_list": [
        {
            "model": "llama-3.1-8b-instant",
            "api_key": groq_api_key,
            "base_url": "https://api.groq.com/openai/v1",

            # Removes AutoGen pricing warning
            "price": [0, 0]
        }
    ],

    "temperature": 0.7,
}

# -----------------------------------
# CALCULATOR TOOL
# -----------------------------------
def calculator(numbers: list, operation: str):

    operation = operation.lower()

    if operation == "sum":
        return sum(numbers)

    elif operation == "average":
        return sum(numbers) / len(numbers)

    elif operation == "max":
        return max(numbers)

    elif operation == "min":
        return min(numbers)

    return """
Invalid operation.

Allowed operations:
- sum
- average
- max
- min
"""


# -----------------------------------
# BRAVE SEARCH TOOL
# -----------------------------------
def brave_search(query: str):

    url = "https://api.search.brave.com/res/v1/web/search"

    headers = {
        "Accept": "application/json",
        "Accept-Encoding": "gzip",
        "X-Subscription-Token": brave_api_key
    }

    params = {
        "q": query,
        "count": 5
    }

    response = requests.get(
        url,
        headers=headers,
        params=params
    )

    data = response.json()

    results = []

    if "web" in data and "results" in data["web"]:

        for item in data["web"]["results"]:

            title = item.get("title", "")
            description = item.get("description", "")
            link = item.get("url", "")

            results.append(
                f"""
Title: {title}

Description: {description}

URL: {link}
"""
            )

    return "\n".join(results)


# -----------------------------------
# PLANNER AGENT
# -----------------------------------
planner = AssistantAgent(
    name="Planner",

    system_message="""
You are a planning agent.

Responsibilities:
- Understand the user request
- Break tasks into steps
- Delegate research tasks
- Delegate calculation tasks
- Do NOT calculate yourself
""",

    llm_config=llm_config
)

# -----------------------------------
# RESEARCHER AGENT
# -----------------------------------
researcher = AssistantAgent(
    name="Researcher",

    system_message="""
You are a research agent.

Responsibilities:
- Research information
- Use brave_search for internet search
- Use calculator for calculations
- Explain results clearly
- Never invent fake data
- Use tools whenever required
""",

    llm_config=llm_config
)

# -----------------------------------
# USER PROXY
# -----------------------------------
user_proxy = UserProxyAgent(
    name="User",

    human_input_mode="ALWAYS",

    code_execution_config=False
)

# -----------------------------------
# REGISTER CALCULATOR TOOL
# -----------------------------------
user_proxy.register_for_execution(
    name="calculator"
)(calculator)

researcher.register_for_llm(
    name="calculator",

    description="""
Calculator tool.

Inputs:
- numbers (list of numbers)
- operation (string)

Allowed operations:
- sum
- average
- max
- min
"""
)(calculator)

# -----------------------------------
# REGISTER BRAVE SEARCH TOOL
# -----------------------------------
user_proxy.register_for_execution(
    name="brave_search"
)(brave_search)

researcher.register_for_llm(
    name="brave_search",

    description="""
Internet web search tool.

Input:
- query (string)

Use this tool whenever factual,
current, or research information
is needed.
"""
)(brave_search)

# -----------------------------------
# GROUP CHAT
# -----------------------------------
groupchat = GroupChat(
    agents=[
        user_proxy,
        planner,
        researcher
    ],

    messages=[],

    max_round=10
)

# -----------------------------------
# GROUP CHAT MANAGER
# -----------------------------------
manager = GroupChatManager(
    groupchat=groupchat,
    llm_config=llm_config
)

# -----------------------------------
# START SYSTEM
# -----------------------------------
print("\nMulti-Agent Research System Started!")
print("Type 'exit' to quit.\n")

# -----------------------------------
# INTERACTIVE LOOP
# -----------------------------------
while True:

    user_input = input("You: ")

    if user_input.lower() == "exit":

        print("\nExiting system...\n")
        break

    user_proxy.initiate_chat(
        manager,
        message=user_input
    )