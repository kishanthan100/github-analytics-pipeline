import requests
import json
import os
from datetime import datetime

REPO = os.getenv("GITHUB_REPO", "apache/airflow")
BASE_URL = "https://api.github.com"
RAW_DATA_PATH = "/opt/airflow/data/raw"

HEADERS = {
    "Accept": "application/vnd.github+json",
}


def fetch_endpoint(endpoint, params=None):
    url = f"{BASE_URL}/repos/{REPO}/{endpoint}"
    print(f"Fetching: {url}")

    response = requests.get(url, headers=HEADERS, params=params)

    if response.status_code == 200:
        data = response.json()
        print(f"Got {len(data)} records from {endpoint}")
        return data
    elif response.status_code == 403:
        print("Rate limit hit. Wait 1 hour or add a GitHub token.")
        return []
    else:
        print(f"Error {response.status_code} from {endpoint}")
        return []


def save_json(data, name):
    today = datetime.now().strftime("%Y-%m-%d")
    folder = f"{RAW_DATA_PATH}/{today}"
    os.makedirs(folder, exist_ok=True)

    filepath = f"{folder}/{name}.json"
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2)

    print(f"Saved → {filepath}")
    return filepath


def fetch_commits():
    print("--- Commits ---")
    data = fetch_endpoint(
        "commits",
        params={"per_page": 150}
    )
    if data:
        save_json(data, "commits")


def fetch_pull_requests():
    print("--- Pull Requests ---")
    data = fetch_endpoint(
        "pulls",
        params={"state": "all", "per_page": 80}
    )
    if data:
        save_json(data, "pull_requests")


def fetch_issues():
    print("--- Issues ---")
    data = fetch_endpoint(
        "issues",
        params={"state": "all", "per_page": 150}
    )
    if data:
        save_json(data, "issues")


def fetch_all():
    print(f"Starting extract — repo: {REPO}")
    fetch_commits()
    fetch_pull_requests()
    fetch_issues()
    print("Extract done.")


if __name__ == "__main__":
    fetch_all()