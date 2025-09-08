import asyncio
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
    agent1 = AssistantAgent(name="MathTeacher", model_client=openai_model_client, system_message="You are a helpful math teacher. Answer the questions to the best of your ability and ask follow-up questions if needed.")
    # system_message is the role description for the agent, which helps it understand its purpose and how to interact with others.
    # Create second AssistantAgent
    agent2 = AssistantAgent(name="Student", model_client=openai_model_client, system_message="You are a curious student. Ask questions to learn more about math concepts.")

    team = RoundRobinGroupChat(participants=[agent1, agent2],termination_condition=MaxMessageTermination(max_messages=6))
    await Console(team.run_stream(task="Lets discuss multiplication and division. Ask questions and provide answers."))
    await openai_model_client.close()

asyncio.run(main())
