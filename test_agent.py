import requests
import time
import sys

def test_api():
    url = "http://localhost:8000/run-agent"
    payload = {"query": "How to improve SEO?"}
    
    print(f"Testing API at {url} with payload: {payload}")
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        data = response.json()
        
        print("\n--- API Response ---")
        print(f"Answer: {data.get('answer')}")
        print(f"Related Concepts: {data.get('related_concepts')}")
        print(f"Source Docs: {len(data.get('source_docs'))} docs retrieved")
        
        if "SEO" in payload["query"] and any("Content Marketing" in c for c in data.get("related_concepts", [])):
            print("\n[PASS] Graph Expansion verified (SEO -> Content Marketing)")
        else:
            print("\n[WARN] Graph Expansion might not have worked as expected.")
            
        print("\n[PASS] API Test Completed Successfully")
        
    except Exception as e:
        print(f"\n[FAIL] API Test Failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    # Wait a bit for server to start if running immediately after
    time.sleep(2)
    test_api()
