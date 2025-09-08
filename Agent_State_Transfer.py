import asyncio
import json
import os

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.conditions import MaxMessageTermination
from autogen_agentchat.messages import MultiModalMessage
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_agentchat.ui import Console
from autogen_core import Image
from autogen_ext.models.openai import OpenAIChatCompletionClient

# Read API key from environment variable
api_key = os.environ.get("OPENAI_API_KEY")
if not api_key:
    raise EnvironmentError("OPENAI_API_KEY environment variable not set.")
os.environ["OPENAI_API_KEY"] = api_key

async def main():
    openai_model_client = OpenAIChatCompletionClient(model="gpt-4o")
    # Create first AssistantAgent
    agent1 = AssistantAgent(name="Helper", model_client=openai_model_client)
    # Create second AssistantAgent
    agent2 = AssistantAgent(name="Backup_Helper", model_client=openai_model_client)
    # Tell agent1 about favorite color
    await Console(agent1.run_stream(task="My favorite color is blue."))

    # Save agent1's memory state
    state = await agent1.save_state()

    # Write the state to a JSON file
    with open("memory.json", "w") as f:
        json.dump(state, f, default=str)

    # Read the saved state back from the JSON file
    with open("memory.json", "r") as f:
        saved_state = json.load(f)

    # Load the saved state into agent2 to demonstrate memory transfer
    await agent2.load_state(saved_state)
    # Ask agent2 about the favorite color to verify memory transfer
    await Console(agent2.run_stream(task="What is my favorite color?"))

    # Clean up by closing the OpenAI client connection
    await openai_model_client.close()

# Run the async main function
asyncio.run(main())
