from langgraph.graph import StateGraph, END
from langgraph.constants import Send
from src.state import AgentState

# Import All Nodes
from src.nodes.planner import planner_node
from src.nodes.researcher import researcher_node
from src.nodes.rag_retriver import rag_node
from src.nodes.writer import writer_node
from src.nodes.publisher import publisher_node

def map_queries_to_workers(state: AgentState):
    """
    The 'Router' Logic:
    Decides which workers to spin up based on the Planner's output.
    """
    tasks = []
    
    # 1. Web Search Tasks
    # Only run if the Planner generated web queries
    if state.get('queries'):
        for q in state['queries']:
            tasks.append(Send("researcher", {"query": q}))
    
    # 2. Internal RAG Task
    # Only run if the Planner generated a specific RAG query
    if state.get('rag_query'):
        print(f"🔍 [Router] Sending task to RAG Agent: '{state['rag_query']}'")
        tasks.append(Send("rag", {"query": state['rag_query']}))
        
    # Safety Check: If both lists are empty (Planner failed), default to web search
    if not tasks:
        print("⚠️ [Router] No specific plan found. Defaulting to generic web search.")
        tasks.append(Send("researcher", {"query": state['topic']}))

    return tasks

# --- Build the Graph ---
workflow = StateGraph(AgentState)

# Add Nodes
workflow.add_node("planner", planner_node)
workflow.add_node("researcher", researcher_node)
workflow.add_node("rag", rag_node)
workflow.add_node("writer", writer_node)
workflow.add_node("publisher", publisher_node)

# Set Entry Point
workflow.set_entry_point("planner")

# Add Conditional Edge (Fan-Out)
# Planner -> Decides -> Spawns multiple Researchers/RAG agents
workflow.add_conditional_edges(
    "planner", 
    map_queries_to_workers, 
    ["researcher", "rag"]
)

# Add Edges (Fan-In)
# All parallel workers send their results to the Writer
workflow.add_edge("researcher", "writer")
workflow.add_edge("rag", "writer")

# Writer -> Publisher -> End
workflow.add_edge("writer", "publisher")
workflow.add_edge("publisher", END)

# Compile
graph = workflow.compile()