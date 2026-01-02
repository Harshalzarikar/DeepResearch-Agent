from typing import TypedDict, List, Annotated
import operator

class AgentState(TypedDict):
    topic: str
    
    # The Plan
    queries: List[str]     # Web search queries
    rag_query: str         # Internal doc query
    
    # The Results
    # We use 'operator.add' so multiple workers can append to this list
    research_data: Annotated[List[str], operator.add]
    
    # The Output
    final_report: str
    file_path: str         # <--- THIS WAS MISSING!              # Where the file was saved