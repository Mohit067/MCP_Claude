from google.adk.agents.llm_agent import Agent
from config import MODEL
from dotenv import load_dotenv

import os
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters

load_dotenv()


root_agent = Agent(
    model=MODEL,
    name='root_agent',
    description='A helpful assistant for user questions.',
    instruction='Answer user questions to the best of your knowledge, you have access to the following tools: list_expenses, add_expense, update_expense, delete_expense, sum_expenses, expenses_by_category, expenses_in_date_range with a MCP server',
    tools=[
        McpToolset(
            connection_params=StdioConnectionParams(
                server_params = StdioServerParameters(
                    command='fastmcp',
                    args=[
                        "run", r"C:\Users\MM0956\Documents\Expense-tracker-MCP\main.py",
                    ],
                ),
            ),
        )
    ],
)
