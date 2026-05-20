from dotenv import load_dotenv
import os
from autogen import AssistantAgent

# Load environment variables
load_dotenv()

# Get API key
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

# Create assistant agent
assistant = AssistantAgent(
    name="assistant",
    system_message="You are a helpful AI assistant.",
    llm_config=llm_config
)

# Chat loop
while True:
    user_input = input("You: ")

    if user_input.lower() == "exit":
        print("Exiting chat...")
        break

    response = assistant.generate_reply(
        messages=[
            {
                "role": "user",
                "content": user_input
            }
        ]
    )

    print("\nAgent:", response, "\n")