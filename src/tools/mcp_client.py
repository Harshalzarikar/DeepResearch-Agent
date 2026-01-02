import os
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# 1. Get Absolute Path to the workspace folder
current_dir = os.getcwd()
workspace_path = os.path.abspath(os.path.join(current_dir, "workspace"))

# Ensure the folder exists
os.makedirs(workspace_path, exist_ok=True)

# 2. Configure Server (Pass the allowed directory)
server_params = StdioServerParameters(
    command="npx.cmd", # Windows requires .cmd
    args=["-y", "@modelcontextprotocol/server-filesystem", workspace_path],
)

async def save_file_via_mcp(filename: str, content: str):
    print(f"🔌 [MCP] Connecting to FileSystem...")
    print(f"🔧 [Debug] Target Folder: {workspace_path}")
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # 3. Create the FULL ABSOLUTE PATH for the file
            # This forces the server to put it exactly where we want
            full_file_path = os.path.join(workspace_path, filename)
            
            # Call the tool
            await session.call_tool(
                "write_file",
                arguments={
                    "path": full_file_path,  # Sending absolute path
                    "content": content
                }
            )
            return full_file_path