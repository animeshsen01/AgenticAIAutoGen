import asyncio
import os

from autogen_agentchat.agents import AssistantAgent, UserProxyAgent
from autogen_agentchat.conditions import MaxMessageTermination, TextMentionTermination
from autogen_agentchat.messages import MultiModalMessage
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_agentchat.ui import Console
from autogen_core import Image
from autogen_ext.models.openai import OpenAIChatCompletionClient
from autogen_ext.tools.mcp import StdioServerParams, McpWorkbench

# Read API key from environment variable
api_key = os.environ.get("OPENAI_API_KEY")
if not api_key:
    raise EnvironmentError("OPENAI_API_KEY environment variable not set.")
os.environ["OPENAI_API_KEY"] = api_key

async def main():
    openai_model_client = OpenAIChatCompletionClient(model="gpt-4o")

    # StdioServerParams is used to connect to MCP Servers.
    # Here we have passed the paramenters to connect to the filesystem MCP server.
    filesystem_server_params = StdioServerParams(
        command="npx",
        args=[
            "-y",
            "@modelcontextprotocol/server-filesystem",
            "/Users/animeshsen/PycharmProjects/AgenticAIAutoGen"
        ],
        read_timeout_seconds=60
    )

    # McpWorkbench is used to create the instance of the MCP tool. Here we pass which server to connect to as an argument
    fs_workbench = McpWorkbench(filesystem_server_params)
    #McpWorkbench is an async function. Hence the below-mentioned
    async with fs_workbench as fs_wb:
        # Create first AssistantAgent
        # To pass the McpWorkbench information to the agent, we need to use workbench as an argument
        math_tutor = AssistantAgent(
            name="MathTeacher",
            model_client=openai_model_client,
            workbench=fs_wb,
            system_message=(
                "You are a helpful math teacher. Answer the questions to the best of your ability and ask follow-up questions if needed."
                "You have access to file system"
                "When the user says Thanks or Done or similar, respond with 'LESSON COMPLETE' and end the conversation."
            )
        )
        #In short, to pass the MCP related information to the agent, we need to use the argument called workbench
        #This workbench takes instance of McpWorkbench as its value
        #McpWorkbench takes the argument to understand the specific MCP Server (in our case file_system)
        #we can use StdioServerParams class to pass the specific information related to specific MCP Server


        # system_message is the role description for the agent, which helps it understand its purpose and how to interact with others.

        # UserProxyAgent is a special agent that allows a user to interact with the chat as if they were an agent.
        user_proxy = UserProxyAgent(name="Animesh")

        team = RoundRobinGroupChat(
            participants=[math_tutor, user_proxy],
            termination_condition=TextMentionTermination("LESSON COMPLETE")
        )
        await Console(team.run_stream(task="I need help with algebra. Feel free to create file for student's learning"))
    await openai_model_client.close()

asyncio.run(main())
