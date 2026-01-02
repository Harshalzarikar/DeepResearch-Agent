import asyncio
from dotenv import load_dotenv
from src.graph import graph

# Load keys
load_dotenv()

async def main():
    print("🚀 Starting Deep Research Agent...")
    
    topic = input("Enter a topic to research: ")
    
    # Run the graph
    inputs = {"topic": topic}
    result = await graph.ainvoke(inputs)
    
    print("\n" + "="*50)
    print("🎉 WORKFLOW COMPLETE")
    print(f"📄 Report saved at: {result['file_path']}")
    print("="*50)

if __name__ == "__main__":
    asyncio.run(main())