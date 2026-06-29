import json
import time
import httpx
from pathlib import Path
from biotrainer.input_files.fasta import read_FASTA

SERVER_URL = "http://127.0.0.1:9540"
EMBED_ENDPOINT = "/api/v1/embeddings_service/embed" 
STATUS_ENDPOINT = "/api/v1/biocentral_service/task_status" 
FASTA_PATH = Path("subsampled_ds.fasta")

def run_embedding_task():
    print(f"Initializing test task against server: {SERVER_URL}")
    if not FASTA_PATH.exists():
        print(f"Error: Cannot find {FASTA_PATH}")
        return

    try:
        sequence_records = read_FASTA(FASTA_PATH)
    except Exception as e:
        print(f"Failed to parse FASTA file: {e}")
        return

    sequence_dict = {record.seq_id: record.seq for record in sequence_records}
    
    payload = {
        "sequence_data": sequence_dict,
        "embedder_name": "facebook/esm2_t12_35M_UR50D"
    }

    submit_url = f"{SERVER_URL.rstrip('/')}/{EMBED_ENDPOINT.lstrip('/')}"
    print(f"Sending request to backend: {submit_url}")
    try:
        with httpx.Client(timeout=60.0) as client:
            response = client.post(submit_url, json=payload)
        
        if response.status_code != 200:
            print(f"Server returned error status {response.status_code}: {response.text}")
            return
            
        result = response.json()
        task_id = result.get("task_id") if isinstance(result, dict) else None
        if not task_id and isinstance(result, str):
            task_id = result

        if not task_id:
            print(f"Received unexpected response structure: {result}")
            return

        print(f"Task successfully queued with ID: {task_id}")
        
        status_url = f"{SERVER_URL.rstrip('/')}/{STATUS_ENDPOINT.lstrip('/')}/{task_id}"
        print("Polling status endpoint to wait for worker registration...")
        
        for attempt in range(5):
            print(f"Polling attempt {attempt + 1}/5 (waiting 4 seconds)...")
            time.sleep(4)
            
            with httpx.Client() as client:
                status_response = client.get(status_url)
            
            if status_response.status_code == 200:
                status_result = status_response.json()
                dtos_data = status_result.get("dtos", [])
                
                if len(dtos_data) > 0:
                    print("Success! Worker updated the task status container.")
                    print(json.dumps(status_result, indent=2))
                    return
                else:
                    print("Container 'dtos' is still empty.")
            else:
                print(f"Server returned status code {status_response.status_code}")
                return
                
        print("\nPolling finished. The 'dtos' array remained empty.")
        print("This indicates the tracking ID may use a different status route or the worker hasn't processed the queue item.")

    except Exception as e:
        print(f"Failed to execute task: {e}")

if __name__ == "__main__":
    run_embedding_task()