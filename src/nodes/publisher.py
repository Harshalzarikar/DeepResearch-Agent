import asyncio
from src.state import AgentState
from src.tools.mcp_client import save_file_via_mcp

async def publisher_node(state: AgentState):
    print("💾 [Publisher] Saving file to disk via MCP...")
    
    # Create a safe filename (replace spaces with underscores)
    filename = f"{state['topic'].replace(' ', '_')}_report.md"
    
    # Call the MCP function we wrote in Phase 1
    file_path = await save_file_via_mcp(filename, state['final_report'])
    
    print(f"✅ File saved successfully at: {file_path}")
    return {"file_path": file_path}