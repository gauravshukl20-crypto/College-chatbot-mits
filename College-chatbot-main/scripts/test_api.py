"""Simple test harness to call the local `/api/chat` endpoint and print response."""
import requests
import os


def test(api_url="http://localhost:8000/api/chat", question="What are the admission criteria?"):
    try:
        resp = requests.post(api_url, json={"message": question, "history": []}, timeout=30)
        print("Status:", resp.status_code)
        try:
            print(resp.json())
        except Exception:
            print(resp.text)
    except Exception as e:
        print("Request failed:", e)


if __name__ == '__main__':
    url = os.getenv('API_URL', 'http://localhost:8000/api/chat')
    test(api_url=url)
