# app/github_reader.py
import requests

GITHUB_API = "https://api.github.com"

def get_default_branch(owner, repo):
    """Finds the default branch (main or master)."""
    url = f"{GITHUB_API}/repos/{owner}/{repo}"
    response = requests.get(url)
    response.raise_for_status()
    return response.json().get("default_branch", "main")


def get_repo_files(owner, repo, path="", branch=None):
    """Recursively get all .py file download URLs from a GitHub repo."""
    if branch is None:
        branch = get_default_branch(owner, repo)

    url = f"{GITHUB_API}/repos/{owner}/{repo}/contents/{path}?ref={branch}"
    response = requests.get(url)
    response.raise_for_status()
    files = []

    for item in response.json():
        if item["type"] == "file" and item["name"].endswith(".py"):
            # ✅ use GitHub API's provided raw download link
            files.append(item["download_url"])
        elif item["type"] == "dir":
            files.extend(get_repo_files(owner, repo, item["path"], branch))
    return files


def get_file_content(file_url):
    """Download the raw content of a file using its direct download URL."""
    print(f"Fetching file content from: {file_url}")
    response = requests.get(file_url)
    response.raise_for_status()
    return response.text
