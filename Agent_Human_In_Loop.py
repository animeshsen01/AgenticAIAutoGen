import asyncio
import os

from autogen_agentchat.agents import AssistantAgent, UserProxyAgent
from autogen_agentchat.conditions import MaxMessageTermination, TextMentionTermination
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
    assistant = AssistantAgent(name="MathTeacher", model_client=openai_model_client, system_message="You are a helpful math teacher. Answer the questions to the best of your ability and ask follow-up questions if needed."
                               "When the user says Thanks or Done or similar, respond with 'LESSON COMPLETE' and end the conversation.")
    # system_message is the role description for the agent, which helps it understand its purpose and how to interact with others.

    # UserProxyAgent is a special agent that allows a user to interact with the chat as if they were an agent.
    user_proxy = UserProxyAgent(name="Animesh")

    team = RoundRobinGroupChat(participants=[assistant, user_proxy],termination_condition=TextMentionTermination("LESSON COMPLETE"))
    await Console(team.run_stream(task="I need help with algebra."))
    await openai_model_client.close()

asyncio.run(main())
