# app/doc_generator.py
def generate_markdown(results, output_path="README_GENERATED.md"):
    content_lines = ["# Auto-generated Technical Documentation\n"]
    for item in results:
        content_lines.append(f"## {item['file']}\n")
        content_lines.append(f"{item['summary']}\n\n")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(content_lines))

    print(f"📄 Documentation generated: {output_path}")
