import asyncio
import os

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.ui import Console
from autogen_ext.models.openai import OpenAIChatCompletionClient

# Read API key from environment variable
api_key = os.environ.get("OPENAI_API_KEY")
if not api_key:
    raise EnvironmentError("OPENAI_API_KEY environment variable not set.")
os.environ["OPENAI_API_KEY"] = api_key

async def main():
    print("Hello, World!")
    openai_model_client = OpenAIChatCompletionClient(model="gpt-4o")
    assistant = AssistantAgent(name="assistant", model_client=openai_model_client)
    await Console(assistant.run_stream(task="What is 25*8?"))
    await openai_model_client.close()

asyncio.run(main())
