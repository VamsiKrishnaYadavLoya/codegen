import os
import ast

def parse_code(repo_path: str):
    """Walk through repo and extract code definitions"""
    print("called parser function")
    code_files = []
    print(f"Walking through repository at: {repo_path}")
    print(f"Contents of the directory: {os.listdir(repo_path)}")
    print(f"📍 Current working directory: {os.getcwd()}")
    for root, _, files in os.walk(repo_path):
        for f in files:
            print(f"ound file: {f}")
            if f.endswith(".py"):
                file_path = os.path.join(root, f)
                try:
                    with open(file_path, "r", encoding="utf-8") as file:
                        tree = ast.parse(file.read())
                        funcs = [n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]
                        classes = [n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
                        code_files.append({
                            "file": file_path,
                            "functions": funcs,
                            "classes": classes
                        })
                except Exception as e:
                    print(f"Error parsing {file_path}: {e}")
    return code_files
