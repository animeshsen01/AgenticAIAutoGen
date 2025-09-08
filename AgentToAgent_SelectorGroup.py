import asyncio
import os

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.conditions import MaxMessageTermination, TextMentionTermination
from autogen_agentchat.messages import MultiModalMessage
from autogen_agentchat.teams import RoundRobinGroupChat, SelectorGroupChat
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
    researcher = AssistantAgent(
        name="ResearcherAgent",
        model_client=openai_model_client,
        system_message="You are a researcher. Your goal is to gather information and provide research findings. Do not write articles or create content - just provide research data and facts."
    )
    # system_message is the role description for the agent, which helps it understand its purpose and how to interact with others.
    # Create second AssistantAgent
    writer = AssistantAgent(
        name="WriterAgent",
        model_client=openai_model_client,
        system_message="You are a writer. Your goal is to create articles based on the research findings provided by the ResearcherAgent. Do not conduct research - just write articles based on the data provided."
    )

    # Create third AssistantAgent
    critic = AssistantAgent(
        name="CriticAgent",
        model_client=openai_model_client,
        system_message="You are a critic. Your goal is to review the articles created by the WriterAgent and provide constructive feedback. Do not write articles or conduct research - just critique the content provided."
                        "Say 'TERMINATE' to end the conversation if you feel satisfied with the article"
    )

    # This is how we can terminate based on multiple conditions.
    termination = TextMentionTermination("TERMINATE") | MaxMessageTermination(max_messages=20)
    # In RoundRobinChat, the participants take turn in the sequence they are added to the team. We don't need to pass LLM as a parameter here, as the sequence of participants is static.
    # In SelectorGroupChat, it will decide which agent will respond next based on the condition with the help of LLM. Here the provided sequence does NOT matter.
    team = SelectorGroupChat(
        participants=[critic, writer, researcher],
        model_client=openai_model_client,
        allow_repeated_speaker=True, # Allow the same agent to respond multiple times in a row
        termination_condition=termination
    )
    await Console(team.run_stream(task="Research and write an article on the impact of AI on society."))
    await openai_model_client.close()

asyncio.run(main())
