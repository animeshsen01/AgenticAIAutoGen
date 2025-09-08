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

# Load secrets from environment variables
openai_api_key = os.environ.get("OPENAI_API_KEY")
jira_url = os.environ.get("JIRA_URL")
jira_username = os.environ.get("JIRA_USERNAME")
jira_api_token = os.environ.get("JIRA_API_TOKEN")
jira_projects_filter = os.environ.get("JIRA_PROJECTS_FILTER")

# Validate secrets
if not openai_api_key:
    raise EnvironmentError("OPENAI_API_KEY environment variable not set.")
if not jira_url:
    raise EnvironmentError("JIRA_URL environment variable not set.")
if not jira_username:
    raise EnvironmentError("JIRA_USERNAME environment variable not set.")
if not jira_api_token:
    raise EnvironmentError("JIRA_API_TOKEN environment variable not set.")
if not jira_projects_filter:
    raise EnvironmentError("JIRA_PROJECTS_FILTER environment variable not set.")

# (No need to reassign os.environ here since we already loaded from it.)

async def main():
    openai_model_client = OpenAIChatCompletionClient(model="gpt-4o")

    # StdioServerParams is used to connect to MCP Servers.
    # Here we have passed the paramenters to connect to the JIRA MCP server.

    jira_mcp_params = StdioServerParams(
        command="docker",
        args=[
            "run", "-i", "--rm",
            "--dns", "8.8.8.8", "--dns", "1.1.1.1",
            "ghcr.io/sooperset/mcp-atlassian:latest"
        ],
        env={
            "JIRA_URL": jira_url,
            "JIRA_USERNAME": jira_username,
            "JIRA_API_TOKEN": jira_api_token,
            "JIRA_PROJECTS_FILTER": jira_projects_filter
        },
        read_timeout_seconds=120
    )

    playwright_mcp_params = StdioServerParams(
        command="npx",
        args=["@playwright/mcp"],
        read_timeout_seconds=120
    )

    # McpWorkbench is used to create the instance of the MCP tool. Here we pass which server to connect to as an argument
    jira_workbench = McpWorkbench(jira_mcp_params)
    playwright_workbench = McpWorkbench(playwright_mcp_params)
    #McpWorkbench is an async function. Hence the below-mentioned
    async with jira_workbench as jira_wb, playwright_workbench as playwright_wb:
        # Create first AssistantAgent
        # To pass the McpWorkbench information to the agent, we need to use workbench as an argument
        bug_analyst = AssistantAgent(
            name="BugAnalyst",
            model_client=openai_model_client,
            workbench=jira_wb,
            system_message=(
                """
                You are a Bug Analyst specializing in Jira defect analysis.

                Your task is as follows:
                Goal - - Your role is to analyze defects and create comprehensive test scenarios.
                1. Retrieve and review the most recent **5 bugs** from the **CreditCardBanking Project** (Project Key: `CRED`) in Jira.
                2. Carefully read their descriptions and identify **recurring issues or common patterns**.
                3. Based on these patterns, design a **detailed user flow** that exercises the core features of the application and can serve as a robust **smoke test scenario**.
                
                Be very specific in your smoke test design:
                - Provide clear, step-by-step manual testing instructions.
                - Include exact **URLs or page routes** to visit.
                - Describe **user actions** (clicks, form inputs, submissions).
                - Clearly state the **expected outcomes or validations** for each step.
                
                If you detect **zero bugs** in the recent Jira query, attempt to re-query or note it clearly.
                
                When your analysis and scenario preparation is complete:
                - Clearly output the final smoke testing steps.
                - Finally, write: **'HANDOFF TO AUTOMATION'** to signal completion of your analysis.
                
                Thank you for your thorough analysis.
                """
            )
        )

        #In short, to pass the MCP related information to the agent, we need to use the argument called workbench
        #This workbench takes instance of McpWorkbench as its value
        #McpWorkbench takes the argument to understand the specific MCP Server (in our case JIRA)
        #we can use StdioServerParams class to pass the specific information related to specific MCP Server
        automation_agent = AssistantAgent(
            name="AutomationAgent",
            model_client=openai_model_client,
            workbench=playwright_wb,
            system_message=(
                "You are a Playwright automation expert. Take the user flow from BugAnalyst "
                "and convert it into executable Playwright commands. Use Playwright MCP tools to  "
                "execute the smoke test. Execute the automated test step by step and report "
                "results clearly, including any errors or successes. Take screenshots at key "
                "points to document the test execution."
                "Make sure expected results in the bug are validated in your flow"
                "Important : Use browser_wait_for to wait for success/error messages\n"
                "   - Wait for buttons to change state (e.g., 'Applying...' to complete)\n"
                "   - Verify expected outcomes as specified by BugAnalyst"
                " Always follow the exact timing and waiting instructions provided"
                "Complete ALL steps before saying 'TESTING COMPLETE, Execute each step fully, don't rush to completion"
                 )
        )

        # system_message is the role description for the agent, which helps it understand its purpose and how to interact with others.

        team = RoundRobinGroupChat(
            participants=[bug_analyst, automation_agent],
            # Align termination with the AutomationAgent's final message.
            termination_condition=TextMentionTermination("TESTING COMPLETE")
        )

        await Console(team.run_stream(task=(
            "BugAnalyst: \n"
            "1. Search for recent bugs in CRED project\n"
            "2.Then design a stable user flow that can be used as a smoke test."
            "3. Use REAL URLs like: https://abcdefgh.com"

            "AutomationAgent:\n"
            "Once ready, automate this flow using Playwright MCP and execute it."
        )))

    await openai_model_client.close()

asyncio.run(main())
