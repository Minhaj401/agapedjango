import requests
import time

def test_rate_limit():
    # Replace this with your API endpoint
    url = "http://localhost:8000/api/questions/"  # or your deployed URL
    
    print("Testing rate limiting...")
    
    # Test normal requests (should succeed)
    print("\n1. Testing normal requests (first 60 should succeed):")
    for i in range(60):
        response = requests.get(url)
        if response.status_code != 200:
            print(f"Request {i+1} failed with status code {response.status_code}")
            return
        if (i + 1) % 10 == 0:
            print(f"Completed {i+1} requests successfully")
    
    # Test rate limit exceeded (should fail)
    print("\n2. Testing rate limit exceeded (request 61 should fail):")
    response = requests.get(url)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    
    # Wait for rate limit to reset
    print("\n3. Waiting 60 seconds for rate limit to reset...")
    time.sleep(60)
    
    # Test after reset (should succeed)
    print("\n4. Testing after rate limit reset:")
    response = requests.get(url)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")

if __name__ == "__main__":
    test_rate_limit()