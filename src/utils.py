# utils.py

import json

def to_toon(data: list[dict]) -> str:
    """
    Converts a list of dictionaries (JSON) to TOON format to save tokens.
    
    Why use this?
    Standard JSON uses too many quotes and brackets: [{"id": 1, "name": "Cotton"}]
    TOON removes them: id,name: 1,Cotton
    This saves ~40% of tokens when sending search results to the LLM.
    """
    if not data:
        return ""
    
    # 1. Grab the headers (keys) from the first item
    # Example: ['title', 'url', 'content']
    headers = list(data[0].keys())
    header_line = ",".join(headers)
    
    # 2. Convert each row values to a comma-separated string
    rows = []
    for item in data:
        # Clean data to avoid breaking the format (remove newlines/commas in content)
        clean_values = [
            str(item.get(key, "")).replace("\n", " ").replace(",", " ") 
            for key in headers
        ]
        rows.append(",".join(clean_values))
    
    # 3. Combine with a clear header format
    # Format: [HEADERS] \n ROW1 \n ROW2
    toon_string = f"[{header_line}]\n" + "\n".join(rows)
    
    return toon_string