import httpx

SERVER_URL = "http://127.0.0.1:9540"
ENDPOINT = "/api/v1/embeddings_service/common_embedders"

def check_available_embedders():
    full_url = f"{SERVER_URL.rstrip('/')}/{ENDPOINT.lstrip('/')}"
    print(f"Querying embedders endpoint: {full_url}")
    
    try:
        with httpx.Client(timeout=10.0) as client:
            response = client.get(full_url)
            
        if response.status_code == 200:
            data = response.json()
            print("Server communication successful!")
            print("\n--- Available Embedders List ---")
            
            # Print out the models returned by the server
            if isinstance(data, list):
                for embedder in data:
                    print(f"- {embedder}")
            elif isinstance(data, dict):
                for key, value in data.items():
                    print(f"{key}: {value}")
            else:
                print(f"Raw response: {data}")
        else:
            print(f"Server returned error status {response.status_code}")
            print(f"Details: {response.text}")
            
    except Exception as e:
        print(f"Failed to communicate with the server: {e}")

if __name__ == "__main__":
    check_available_embedders()