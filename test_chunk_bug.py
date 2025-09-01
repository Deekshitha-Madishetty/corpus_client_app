import requests
import uuid

# --- Configuration ---
# You must fill these in with your real credentials
YOUR_ACCESS_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJleHAiOjE3NTY3Mjg5MjgsInN1YiI6ImEwMTNiMDcwLWYyMDEtNDRlZS05MTg4LTFhMjllNWZmMTQwNiJ9.xjNuA4WtF8-gIGTdUkJtfLM9ZN40QYvATAShtVZNWjo"
# --- End of Configuration ---

API_BASE_URL = "https://api.corpus.swecha.org/api/v1"

def test_chunk_upload_bug():
    if "PASTE" in YOUR_ACCESS_TOKEN:
        print("!!! ERROR: Please edit the script and fill in your ACCESS_TOKEN. !!!")
        return

    headers = {"Authorization": f"Bearer {YOUR_ACCESS_TOKEN}"}
    
    # Create some fake file data
    fake_file_data = b"this is the content of a fake file"
    filename = "test.txt"

    files = {'chunk': (filename, fake_file_data, 'text/plain')}
    data = {
        "upload_uuid": str(uuid.uuid4()),
        "chunk_index": 0,
        "total_chunks": 1,
        "filename": filename
    }

    print(f"--- Testing endpoint: POST {API_BASE_URL}/records/upload/chunk ---")
    try:
        response = requests.post(f"{API_BASE_URL}/records/upload/chunk", headers=headers, data=data, files=files)
        
        print(f"Server responded with Status Code: {response.status_code}")
        print(f"Server response body: {response.text}")

        if response.status_code == 200:
            print("\n--- RESULT: SUCCESS! The bug appears to be fixed. ---")
        else:
            print("\n--- RESULT: FAILURE. The server failed as expected. The bug still exists. ---")

    except Exception as e:
        print(f"\nAn error occurred: {e}")

if __name__ == "__main__":
    test_chunk_upload_bug()