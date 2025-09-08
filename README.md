# AgenticAIAutoGen

## Overview
AgenticAIAutoGen is a collection of multi-agent automation patterns built on top of `autogen_agentchat` and the Model Context Protocol (MCP). It demonstrates how to assemble specialized agents—database, API, Playwright (UI test automation), Excel, web-surfer, and human-in-the-loop—into coordinated teams to execute end‑to‑end workflows.

At a high level, the repository provides an `AgentFactory` that constructs role-specific `AssistantAgent`s with preconfigured MCP workbenches so each agent can use the right external tools (MySQL, REST APIs, Playwright, Filesystem/Excel, etc.). Example scripts show agent-to-agent coordination, state transfer between agents, multimodal interactions, and a realistic registration workflow that spans database → API → Excel.

## Architecture
- **`framework/AgentFactory.py`**: Central factory for building agents with the appropriate MCP toolchains.
  - `create_database_agent` → MySQL MCP workbench
  - `create_api_agent` → REST API MCP workbench
  - `create_excel_agent` → Excel MCP workbench
  - `create_playwright_agent` → Playwright MCP workbench
- **`framework/mcp_config.py`**: Encapsulates MCP server configurations using `StdioServerParams` and `McpWorkbench`.
  - MySQL (host/user/password/db), REST API (base URL, headers), Playwright, Filesystem, Excel
- **`framework/CallAgents.py`**: Orchestrated, sequential team workflow:
  1) DatabaseAgent prepares registration data from MySQL
  2) APIAgent registers and logs in via REST API (using the exact DB data)
  3) ExcelAgent writes successful registrations to an Excel file
- Additional examples:
  - `JIRA_Playwright_Agent_MCP.py`: Bug analysis via JIRA MCP → automated smoke test with Playwright MCP.
  - `Agent_Human_In_Loop.py`: Human proxy agent collaborating with an assistant.
  - `AgentToAgent_RoundRobin.py`: Two agents conversing in round‑robin style.
  - `AgentToAgent_SelectorGroup.py`: Selector-driven turn-taking among Researcher/Writer/Critic.
  - `Agent_State_Transfer.py`: Save and load agent memory state to transfer knowledge.
  - `MultiModalMessage.py`: Vision + text with images.
  - `MultiModalWebSurfer.py`: Web browsing and reasoning with Playwright‑powered surfer.

## Prerequisites
- Python 3.12+
- Node.js + npm (for MCP servers invoked via `npx`)
- Docker (required for the JIRA MCP example)
- A running MySQL instance for DB examples
- OpenAI API key

## Environment Variables
Set the following before running scripts:

- Required for most examples:
  - `OPENAI_API_KEY`

- Required for `JIRA_Playwright_Agent_MCP.py`:
  - `JIRA_URL`
  - `JIRA_USERNAME`
  - `JIRA_API_TOKEN`
  - `JIRA_PROJECTS_FILTER` (e.g., project key filter)

- MySQL credentials are configured in `framework/mcp_config.py` within `get_my_sql_workbench()` and should match your local DB:
  - `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DATABASE`

Tip: Use a `.env` file and a loader in your shell or Python for convenience.

## Installation
Install Python and Node dependencies appropriate to your environment. The code relies on the `autogen_agentchat` and `autogen_ext` packages and MCP servers invoked via `npx`.

Example (adjust to your setup):
```bash
# Python deps (example names; pin versions as needed)
pip install autogen-agentchat autogen-ext

# MCP servers used via npx in mcp_config.py / scripts
# REST API MCP
npx -y dkmaker-mcp-rest-api --help
# Playwright MCP
npx -y @playwright/mcp --help
# Filesystem MCP
npx -y @modelcontextprotocol/server-filesystem --help
# Excel MCP via Smithery runner
npx -y @smithery/cli run @negokaz/excel-mcp-server --help

# JIRA MCP (Docker image pulled at runtime)
docker pull ghcr.io/sooperset/mcp-atlassian:latest
```

## Usage
Run any of the example scripts directly. Ensure environment variables and external services (MySQL, Docker) are available.

- Registration pipeline (DB → API → Excel):
```bash
python framework/CallAgents.py
```
- JIRA analysis → Playwright automation:
```bash
python JIRA_Playwright_Agent_MCP.py
```
- Human‑in‑the‑loop demo:
```bash
python Agent_Human_In_Loop.py
```
- Round‑robin two agents:
```bash
python AgentToAgent_RoundRobin.py
```
- Selector group (Researcher/Writer/Critic):
```bash
python AgentToAgent_SelectorGroup.py
```
- State transfer between agents:
```bash
python Agent_State_Transfer.py
```
- Multimodal (image understanding):
```bash
python MultiModalMessage.py
```
- Web surfer (Playwright‑powered browsing):
```bash
python MultiModalWebSurfer.py
```

## Notes and Customization
- Paths and credentials in `framework/mcp_config.py` (e.g., MySQL, Excel key placeholder, filesystem root) are examples—update them for your machine and secrets.
- In `AgentFactory.create_playwright_agent`, the agent name is currently set to `"ExcelAgent"`; you may rename it to `"PlaywrightAgent"` if you prefer clearer logging.
- The Excel MCP requires a valid `--key` for `@negokaz/excel-mcp-server`—replace the placeholder.
- For the REST API example (`CallAgents`), the flow targets `https://abcdefgh.com` and expects you to maintain unique emails and proper formats as described in the agent prompts.

## License
Proprietary or TBD. Update this section as appropriate. 