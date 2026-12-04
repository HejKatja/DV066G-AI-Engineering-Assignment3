
#!/usr/bin/env python3
"""
AI Report Classifier - Classifies user reports using a local Ollama model.
Reads .txt files from the reports folder and classifies them as Bug, Question, or Feature Request.
"""

import os
import csv
from ollama import chat


def classify_report(text: str) -> str:
    """
    Classify a report text using the Ollama API.

    Args:
        text: The report text to classify

    Returns:
        Category: 'Bug', 'Question', or 'Feature Request'
    """
    prompt = f"""Classify this user report into one of these categories: Bug, Question, or Feature Request.

Report text:
{text}

Please provide only the category name (no explanation)."""

    response = chat(
        model="qwen3.5:4b",
        messages=[{"role": "user", "content": prompt}],
        stream=False
    )

    # Extract the category from the response
    classification = response["message"]["content"].strip()

    return classification


def main():
    """Main function to process all reports and save results."""
    # Get the directory where this script is located
    script_dir = os.path.dirname(os.path.abspath(__file__))
    reports_dir = os.path.join(script_dir, "reports")
    output_file = os.path.join(reports_dir, "results.csv")

    # Ensure reports directory exists
    if not os.path.exists(reports_dir):
        os.makedirs(reports_dir)

    # Find all .txt files in the reports folder
    txt_files = [f for f in os.listdir(reports_dir) if f.endswith('.txt')]

    results = []

    for filename in txt_files:
        filepath = os.path.join(reports_dir, filename)

        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                report_text = f.read()

            category = classify_report(report_text)
            results.append({
                'filename': filename,
                'category': category
            })
            print(f"checking report {len(results)}. its a {category}.")

        except Exception as e:
            print(f"Error processing {filename}: {e}")

    # Write results to CSV
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['filename', 'category'])
        writer.writeheader()
        writer.writerows(results)

    print(f"Processed {len(results)} reports. Results saved to {output_file}")


if __name__ == "__main__":
    main()