# app/main.py
import os
from fastapi import FastAPI, Query, Response
from fastapi.responses import HTMLResponse, FileResponse
from tqdm import tqdm
from app.github_reader import get_repo_files, get_file_content, get_default_branch
from app.summarizer import CodeSummarizer
from app.doc_generator import generate_markdown

app = FastAPI(title="AI Documentation Generator")

# -----------------------------------------------
# 1️⃣ Serve a simple web UI
# -----------------------------------------------
@app.get("/", response_class=HTMLResponse)
def home():
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>AI Documentation Generator</title>
        <style>
            body { font-family: Arial; background-color: #f7f7f7; margin: 0; padding: 0; }
            .container { max-width: 700px; margin: 60px auto; background: white; padding: 40px;
                         border-radius: 12px; box-shadow: 0 4px 8px rgba(0,0,0,0.1); }
            h1 { text-align: center; color: #333; }
            input[type=text] { width: 100%; padding: 12px; border: 1px solid #ccc; border-radius: 8px; }
            button { background-color: #4CAF50; color: white; padding: 12px 20px; border: none;
                     border-radius: 8px; cursor: pointer; width: 100%; margin-top: 12px; }
            button:hover { background-color: #45a049; }
            .output { margin-top: 20px; text-align: center; }
            .loading { color: #555; margin-top: 10px; font-style: italic; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1> AI Documentation Generator</h1>
            <p>Enter a public GitHub repository URL:</p>
            <input id="repo_url" type="text" placeholder="https://github.com/user/repo">
            <button onclick="generateDocs()">Generate README.md</button>
            <div class="output" id="output"></div>
        </div>

        <script>
            async function generateDocs() {
                const repoUrl = document.getElementById("repo_url").value.trim();
                if (!repoUrl) {
                    alert("Please enter a GitHub repository URL");
                    return;
                }

                document.getElementById("output").innerHTML =
                    '<div class="loading">⏳ Generating documentation... Please wait...</div>';

                try {
                    const response = await fetch(`/generate_from_github?repo_url=${encodeURIComponent(repoUrl)}`);
                    const data = await response.json();

                    if (data.status === "success") {
                        document.getElementById("output").innerHTML =
                            `✅ README generated successfully!<br>
                             <a href="/download?filename=${data.output_file}" download>
                             📥 Click here to download README.md</a>`;
                    } else {
                        document.getElementById("output").innerHTML =
                            `❌ Error: ${data.error || 'Failed to generate README'}`;
                    }
                } catch (err) {
                    document.getElementById("output").innerHTML =
                        `❌ An error occurred: ${err}`;
                }
            }
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


# -----------------------------------------------
# 2️⃣ Core API to generate README
# -----------------------------------------------
@app.get("/generate_from_github")
def generate_from_github(repo_url: str = Query(..., description="Public GitHub repository URL")):
    """
    Connects to a public GitHub repository, fetches all Python files,
    summarizes each, and generates a documentation README.
    """
    # Extract owner/repo
    try:
        parts = repo_url.rstrip("/").split("/")
        owner, repo = parts[-2], parts[-1]
    except Exception:
        return {"error": "Invalid GitHub URL format. Example: https://github.com/user/repo"}

    # Detect branch
    branch = get_default_branch(owner, repo)
    print(f"📂 Fetching repo: {owner}/{repo} (default branch: {branch})")

    # Get all .py files
    try:
        file_urls = get_repo_files(owner, repo, branch=branch)
    except Exception as e:
        return {"error": f"Failed to fetch repo files: {e}"}

    if not file_urls:
        return {"error": "No Python files found in the repository."}

    summarizer = CodeSummarizer()
    results = []

    for url in tqdm(file_urls, desc="Processing files"):
        try:
            code = get_file_content(url)
            summary = summarizer.summarize_code(code)
            relative_path = url.split(f"/{repo}/")[1]
            results.append({"file": relative_path, "summary": summary})
        except Exception as e:
            results.append({"file": url, "summary": f"Error summarizing: {e}"})

    # Save README
    output_filename = f"README_GENERATED_{repo}.md"
    generate_markdown(results, output_path=output_filename)
    print(f"✅ Documentation generated: {output_filename}")

    return {
        "status": "success",
        "repo": repo_url,
        "branch": branch,
        "files_processed": len(results),
        "output_file": output_filename
    }


# -----------------------------------------------
# 3️⃣ Download endpoint
# -----------------------------------------------
@app.get("/download")
def download_readme(filename: str):
    """Download the generated README file."""
    if not os.path.exists(filename):
        return Response("File not found", status_code=404)
    return FileResponse(
        path=filename,
        filename=os.path.basename(filename),
        media_type="text/markdown"
    )
