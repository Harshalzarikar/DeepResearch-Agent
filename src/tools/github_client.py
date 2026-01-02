# src/tools/github_client.py
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import os

# Configuration for the GitHub Server
server_params = StdioServerParameters(
    command="npx",
    args=["-y", "@modelcontextprotocol/server-github"], # <--- Just changed this!
    env={"GITHUB_PERSONAL_ACCESS_TOKEN": os.getenv("GITHUB_TOKEN")}
)

async def search_github_repo(repo_name: str, query: str):
    print(f"🔌 [MCP] Connecting to GitHub...")
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # Use the 'search_code' tool provided by GitHub MCP
            result = await session.call_tool(
                "search_code",
                arguments={"q": f"{query} repo:{repo_name}"}
            )
            return result