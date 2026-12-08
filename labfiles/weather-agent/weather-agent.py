# Before running the sample:
#    pip install "azure-ai-projects>=2.1.0" python-dotenv
# Configure AZURE_AI_PROJECT_ENDPOINT and AGENT_NAME in the adjacent .env file.

import os
from pathlib import Path

from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"))

endpoint = os.environ["AZURE_AI_PROJECT_ENDPOINT"]
agent_name = os.environ["AGENT_NAME"]
user_message = "Use the Weather tool to get the current weather in Seattle with format \"3\"."

with (
    DefaultAzureCredential() as credential,
    AIProjectClient(
        endpoint=endpoint,
        credential=credential,
        allow_preview=True,
    ) as project_client,
):
    openai_client = project_client.get_openai_client(
        agent_name=agent_name
    )

    conversation = openai_client.conversations.create()

    print("Chat with WeatherAgent. Type 'quit' to exit.")

    while True:
        user_message = input("\nYou: ").strip()

        if user_message.lower() in ("quit", "exit"):
            break

        if not user_message:
            continue

        response = openai_client.responses.create(
            conversation=conversation.id,
            input=[
                {
                    "role": "user",
                    "content": user_message,
                }
            ],
        )

        if response.status == "failed":
            print(f"\nAgent request failed: {response.error}")
            break

        print(f"\nAgent: {response.output_text}")

        if response.status == "incomplete":
            print(f"Response incomplete: {response.incomplete_details}")