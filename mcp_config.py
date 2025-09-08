from autogen_ext.tools.mcp import StdioServerParams, McpWorkbench
import os


class McpConfig:
    def __init__(self):
        pass

    def get_my_sql_workbench(self):
        mysql_mcp_params = StdioServerParams(
            command="/Library/Frameworks/Python.framework/Versions/3.12/bin/uv",
            args=[
                "--directory",
                "/Library/Frameworks/Python.framework/Versions/3.12/lib/python3.12/site-packages",
                "run",
                "mysql_mcp_server"
            ],
            env={
                "MYSQL_HOST": os.environ.get("MYSQL_HOST", "localhost"),
                "MYSQL_PORT": os.environ.get("MYSQL_PORT", "3306"),
                "MYSQL_USER": os.environ.get("MYSQL_USER", ""),
                "MYSQL_PASSWORD": os.environ.get("MYSQL_PASSWORD", ""),
                "MYSQL_DATABASE": os.environ.get("MYSQL_DATABASE", "")
            },
            read_timeout_seconds=60  # Added from your example for completeness
        )
        mysql_workbench = McpWorkbench(mysql_mcp_params)
        return mysql_workbench

    def get_rest_api_workbench(self):
        """
        Creates and returns an McpWorkbench instance configured for the REST API MCP.
        """
        rest_api_mcp_params = StdioServerParams(
            command="npx",
            args=[
                "-y",
                "dkmaker-mcp-rest-api"
            ],
            env={
                "REST_BASE_URL": "https://rahulshettyacademy.com",
                "HEADER_Accept": "application/json"
            },
            read_timeout_seconds=60  # Keeping timeout for consistency
        )
        rest_api_workbench = McpWorkbench(rest_api_mcp_params)
        return rest_api_workbench

    def get_playwright_workbench(self):
        """
        Creates and returns an McpWorkbench instance configured for the Playwright MCP.
        """
        playwright_mcp_params = StdioServerParams(
            command="npx",
            args=[
                "@playwright/mcp@latest"
            ],
            read_timeout_seconds=60
        )
        playwright_workbench = McpWorkbench(playwright_mcp_params)
        return playwright_workbench

    def get_filesystem_workbench(self):
        """
        Creates and returns an McpWorkbench instance configured for the Filesystem MCP.
        """
        filesystem_root = os.environ.get("FILESYSTEM_ROOT", "")
        filesystem_mcp_params = StdioServerParams(
            command="npx",
            args=[
                "-y",
                "@modelcontextprotocol/server-filesystem",
                filesystem_root
            ],
            read_timeout_seconds=60
        )
        filesystem_workbench = McpWorkbench(filesystem_mcp_params)
        return filesystem_workbench

    def get_excel_workbench(self):
        """
        Creates and returns an McpWorkbench instance configured for the Excel MCP.
        """
        excel_mcp_key = os.environ.get("EXCEL_MCP_KEY", "")
        excel_mcp_params = StdioServerParams(
            command="npx",
            args=[
                "-y",
                "@smithery/cli@latest",
                "run",
                "@negokaz/excel-mcp-server",
                "--key",
                excel_mcp_key
            ],
            read_timeout_seconds=60
        )
        excel_workbench = McpWorkbench(excel_mcp_params)
        return excel_workbench




