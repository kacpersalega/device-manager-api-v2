import requests

BASE_URL = "http://127.0.0.1:8000"

def list_devices():
    r = requests.get(f"{BASE_URL}/devices", timeout=5)
    r.raise_for_status()
    return r.json()

if __name__ == "__main__":
    print(list_devices())