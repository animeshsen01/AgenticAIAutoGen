import asyncio
import os

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.messages import MultiModalMessage
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_agentchat.ui import Console
from autogen_core import Image
from autogen_ext.agents.web_surfer import MultimodalWebSurfer
from autogen_ext.models.openai import OpenAIChatCompletionClient

# Read API key from environment variable
api_key = os.environ.get("OPENAI_API_KEY")
if not api_key:
    raise EnvironmentError("OPENAI_API_KEY environment variable not set.")
os.environ["OPENAI_API_KEY"] = api_key

async def main():
    openai_model_client = OpenAIChatCompletionClient(model="gpt-4o")

    # MultimodalWebSurfer has inbuilt capabilities to navigate the web using playwwright chromium, extract information, and summarize content.
    # It can do reasoning and web browser automation using Playwright.
    web_surfer_agent = MultimodalWebSurfer(name= "WebSurfer",
                                           model_client=openai_model_client,
                                           headless=False,
                                           animate_actions=True
                                           )

    team = RoundRobinGroupChat(participants=[web_surfer_agent],max_turns=3)
    await Console(team.run_stream(task="Navigate to the Wikipedia page for 'Artificial Intelligence' and summarize the content."))
    await openai_model_client.close()

asyncio.run(main())

