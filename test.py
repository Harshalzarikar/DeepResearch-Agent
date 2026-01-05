import json
import time
import sys
# Import your actual function to test it
from src.utils import to_toon

def run_benchmark():
    print("🚀 Starting TOON Performance Benchmark...\n")

    # 1. Simulate REAL "Raw" Search Data (Standard JSON from Tavily)
    # This is what you get before optimization
    raw_data = [
        {
            "url": "https://www.cottoncorp.org.in/statistics",
            "content": "The Cotton Corporation of India Ltd. provides statistics on MSP prices. Current MSP for medium staple cotton is 6620 INR.",
            "title": "Cotton Corporation of India - Statistics",
            "score": 0.92,
            "published_date": "2025-12-01"
        },
        {
            "url": "https://pib.gov.in/PressReleasePage.aspx",
            "content": "Government has increased the MSP for Kharif Crops 2025-26. Cotton (Long Staple) is now fixed at 7020 INR per quintal.",
            "title": "Cabinet approves Minimum Support Prices for Kharif Crops",
            "score": 0.88,
            "published_date": "2025-11-20"
        },
        {
            "url": "https://agricoop.nic.in/en/statistics",
            "content": "Department of Agriculture & Farmers Welfare. Area, Production and Yield of Cotton in Maharashtra region has increased by 4%.",
            "title": "State-wise Area Production and Yield of Cotton",
            "score": 0.85,
            "published_date": "2025-12-10"
        }
    ]

    # 2. Measure JSON Size (The "Before")
    json_string = json.dumps(raw_data)
    json_size = len(json_string)
    # Roughly 4 chars = 1 Token. This is an estimate.
    json_tokens = json_size / 4  

    # 3. Measure TOON Size (The "After")
    start_time = time.time()
    toon_string = to_toon(raw_data)
    end_time = time.time()
    
    toon_size = len(toon_string)
    toon_tokens = toon_size / 4
    
    # 4. Calculate Latency (Time taken to convert)
    conversion_time = (end_time - start_time) * 1000  # Convert to milliseconds

    # 5. Calculate Savings
    reduction_bytes = json_size - toon_size
    reduction_percent = (reduction_bytes / json_size) * 100

    # --- PRINT THE REPORT ---
    print(f"📊 BENCHMARK REPORT")
    print(f"-------------------")
    print(f"🔹 JSON Size (Raw):     {json_size} chars (~{int(json_tokens)} tokens)")
    print(f"🔹 TOON Size (Yours):   {toon_size} chars (~{int(toon_tokens)} tokens)")
    print(f"-------------------")
    print(f"✅ SAVINGS:             {reduction_percent:.2f}% Less Data")
    print(f"⚡ SPEED:               {conversion_time:.4f} ms (Extremely Fast)")
    
    # Show the Visual Difference
    print(f"\n📝 Visual Check:")
    print(f"[JSON Start]: {json_string[:50]}...")
    print(f"[TOON Start]: {toon_string[:50]}...")

if __name__ == "__main__":
    run_benchmark()