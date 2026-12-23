
import os
import re
from datetime import datetime
import sqlite3
import requests
import json

# --------------------------------------------------
# Settings
# --------------------------------------------------

DB_FILE = "bible.db"
TRANSLATION = "DRA"
# `MODEL = "Gemma3:latest"
MODEL = "deepseek-r1:1.5b"
OUTPUT_DIR = "output"

OLLAMA_URL = "http://localhost:11434/api/generate"


# --------------------------------------------------
# Ask Ollama for Bible references
# --------------------------------------------------

def get_references(question):

    prompt = f"""
You are a Catholic Bible reference assistant.

Identify the Bible passages that answer this question:

{question}

Return a JSON object with this structure:

{{
    "passages": [
        {{
            "book": "Matthew",
            "chapter": 26,
            "start_verse": 36,
            "end_verse": 46,
            "event": "Prayer in Gethsemane"
        }}
    ]
}}

Include all relevant passages.
Use accurate chapter and verse ranges.
Return valid JSON only.
"""

    payload = {
        "model": MODEL,
        "prompt": prompt,
        "format": "json",
        "stream": False
    }

    for attempt in range(2):

        response = requests.post(OLLAMA_URL, json=payload)
        response.raise_for_status()

        result = response.json()
        data = json.loads(result["response"])

        if data.get("passages"):
            return data

        print(f"Ollama returned no passages. Attempt {attempt + 1} of 2.")

    return data

# --------------------------------------------------
# Retrieve verses from SQLite
# --------------------------------------------------

def get_passage(book, chapter, start_verse, end_verse):

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT verse, text
        FROM verses
        WHERE translation = ?
          AND book = ?
          AND chapter = ?
          AND verse BETWEEN ? AND ?
        ORDER BY verse
    """, (TRANSLATION, book, chapter, start_verse, end_verse))

    results = cursor.fetchall()
    conn.close()

    return results



def save_markdown(question, passages):

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Create a filename from the question
    filename = re.sub(r'[^a-zA-Z0-9]+', '_', question)
    filename = filename.strip('_').lower()
    filename = filename[:50]

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    filepath = os.path.join(
        OUTPUT_DIR,
        f"{filename}_{timestamp}.md"
    )

    with open(filepath, "w", encoding="utf-8") as file:

        file.write(f"# {question}\n\n")
        file.write(f"**Translation:** {TRANSLATION}\n\n")
        file.write(f"**Date:** {datetime.now().strftime('%B %d, %Y')}\n\n")

        for passage in passages:

            book = passage["book"]
            chapter = int(passage["chapter"])
            start = int(passage["start_verse"])
            end = int(passage["end_verse"])
            event = passage.get("event", "")

            file.write(f"## {book} {chapter}:{start}-{end}\n\n")

            if event:
                file.write(f"*{event}*\n\n")

            for verse_number, text in passage["verses"]:
                file.write(f"{verse_number}. {text}\n\n")

    print(f"\nMarkdown saved to: {filepath}")


# --------------------------------------------------
# Main program
# --------------------------------------------------

def main():

    print("\nBible Verse Retrieval")
    print("--------------------")
    print(f"Translation: {TRANSLATION}")
    print(f"Model: {MODEL}\n")

    while True:

        question = input("What would you like to find? ").strip()

        if not question:
            continue

        if question.lower() in ("q", "quit", "exit"):
            break

        print("\nAsking Ollama...\n")

        try:
            data = get_references(question)

            print("\nDEBUG data:", data)

            passages = data.get("passages", [])

            print("\nDEBUG passages:", len(passages))

            if not passages:
                print("Ollama did not return any passages.")
                continue
            else:
                print("DEBUG: passages are present. Continuing.")

            retrieved_passages = []
            for passage in passages:

                book = passage["book"]
                chapter = int(passage["chapter"])
                start = int(passage["start_verse"])
                end = int(passage["end_verse"])
                event = passage.get("event", "")

                print(f"\n{'=' * 60}")
                print(f"{book} {chapter}:{start}-{end}")
                if event:
                    print(event)
                print("-" * 60)

                verses = get_passage(book, chapter, start, end)

                expected = end - start + 1
                retrieved = len(verses)

                if retrieved != expected:
                    print(f"WARNING: Expected {expected} verses, found {retrieved}.")

                if not verses:
                    print("No verses found in database.")
                    continue

                for verse_number, text in verses:
                    print(f"{verse_number}. {text}")

                retrieved_passages.append({
                    "book": book,
                    "chapter": chapter,
                    "start_verse": start,
                    "end_verse": end,
                    "event": event,
                    "verses": verses
                })
                    
                if retrieved_passages:
                    answer = input("\nSave results as Markdown? (y/n): ").strip().lower()

                    if answer == "y":
                        save_markdown(question, retrieved_passages)

            print(f"\n{'=' * 60}\n")

        except requests.RequestException as error:
            print(f"Ollama connection error: {error}")

        except (ValueError, KeyError, TypeError) as error:
            print(f"Response processing error: {error}")


if __name__ == "__main__":
    main()

