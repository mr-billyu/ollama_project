#!/usr/bin/env python3

import sqlite3
import json
from pathlib import Path
from html import escape

# Configuration
DB_FILE = "bible.db"
JSON_FILE = "references.json"
OUTPUT_DIR = Path("bible_verses")

# Set these to a value to skip the corresponding input prompt.
# TRANSLATION: "DRA", "CPDV", "BOTH", or None
# OUTPUT_TYPE: "TXT", "HTML", or None

TRANSLATION = "DRA"
OUTPUT_TYPE = "HTML" 


def get_verses(book, chapter, start_verse, end_verse, translation):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()

    cur.execute("""
        SELECT verse, text
        FROM verses
        WHERE translation = ?
          AND book = ?
          AND chapter = ?
          AND verse BETWEEN ? AND ?
        ORDER BY verse
    """, (translation, book, chapter, start_verse, end_verse))

    results = cur.fetchall()
    conn.close()
    return results


def choose_translation():
    if TRANSLATION is not None:
        choice = TRANSLATION.upper()
        translations = {
            "DRA": ["DRA"],
            "CPDV": ["CPDV"],
            "BOTH": ["DRA", "CPDV"]
        }
        if choice not in translations:
            raise ValueError("TRANSLATION must be DRA, CPDV, BOTH, or None.")
        return translations[choice]

    print("\nTranslation:")
    print("1. Douay-Rheims")
    print("2. CPDV")
    print("3. Both")

    choice = input("Choose 1, 2, or 3: ").strip()

    translations = {
        "1": ["DRA"],
        "2": ["CPDV"],
        "3": ["DRA", "CPDV"]
    }

    return translations.get(choice)


def choose_output_type():
    if OUTPUT_TYPE is not None:
        choice = OUTPUT_TYPE.upper()
        if choice not in ("TXT", "HTML"):
            raise ValueError("OUTPUT_TYPE must be TXT, HTML, or None.")
        return choice

    print("\nOutput type:")
    print("1. Text")
    print("2. HTML")

    choice = input("Choose 1 or 2: ").strip()

    return {"1": "TXT", "2": "HTML"}.get(choice)


def main():
    print("\nBible Passage Retrieval")
    print("-----------------------")

    # Read JSON input
    try:
        data = json.loads(
            Path(JSON_FILE).read_text(encoding="utf-8")
        )
    except FileNotFoundError:
        print(f"Cannot find {JSON_FILE}.")
        return
    except json.JSONDecodeError as e:
        print(f"Invalid JSON file: {e}")
        return

    passages = data.get("passages", [])
    document_title = data.get("title", "Bible Passages")

    if not passages:
        print("No passages found in JSON file.")
        return

    # Use translation from JSON if provided.
    json_translation = data.get("translation")

    if json_translation:
        choice = json_translation.upper()
        translation_options = {
            "DRA": ["DRA"],
            "CPDV": ["CPDV"],
            "BOTH": ["DRA", "CPDV"]
        }

        translations = translation_options.get(choice)

        if translations is None:
            print(f"Invalid translation in JSON: {json_translation}")
            return
    else:
        translations = choose_translation()

    if translations is None:
        print("Invalid translation choice.")
        return

    output_type = choose_output_type()
    if output_type is None:
        print("Invalid output type.")
        return

    OUTPUT_DIR.mkdir(exist_ok=True)

    # Prepare combined HTML documents
    combined_documents = {}

    for translation in translations:
        combined_documents[translation] = [
            "<!DOCTYPE html>",
            "<html>",
            "<head>",
            '<meta charset="UTF-8">',
            f"<title>{escape(document_title)}</title>",
            "</head>",
            "<body>",
            f"<h2>{escape(document_title)}</h2>"
        ]

    combined_lines = [
    "<!DOCTYPE html>",
    "<html>",
    "<head>",
    '<meta charset="UTF-8">',
    f"<title>{escape(document_title)}</title>",
    "</head>",
    "<body>",
    f"<h2>{escape(document_title)}</h2>"
]

    for passage in passages:
        try:
            book = passage["book"]
            chapter = int(passage["chapter"])
            start_verse = int(passage["start_verse"])
            end_verse = int(passage["end_verse"])
            event = passage.get("event", "")
        except (KeyError, ValueError, TypeError) as e:
            print(f"Invalid passage entry: {e}")
            continue

        if chapter < 1 or start_verse < 1 or end_verse < start_verse:
            print(f"Invalid verse range: {book} {chapter}")
            continue

        title = f"{book} {chapter}:{start_verse}-{end_verse}"

        print(f"\n{title}")
        if event:
            print(event)

        for translation in translations:
            print(f"\n--- {translation} ---")

            combined_lines = combined_documents[translation]

            combined_lines.append(
                f"<h3>{escape(book)} {chapter}:{start_verse}-{end_verse}</h3>"
            )

            if event:
                combined_lines.append(f"<p><em>{escape(event)}</em></p>")

            results = get_verses(
                book, chapter, start_verse, end_verse, translation
            )

            if not results:
                print("No verses found.")
                combined_lines.append("<p>No verses found.</p>")
                continue

            # Check for missing verses
            found = {verse for verse, text in results}
            expected = set(range(start_verse, end_verse + 1))
            missing = sorted(expected - found)

            if missing:
                print(f"Warning: Missing verses: {missing}")

            for verse, text in results:
                print(f"{verse}. {text}")

            for verse, text in results:
                combined_lines.append(
                    f"<p><strong>{verse}</strong> {escape(text)}</p>"
                )

            # Build filename with sequence number
            extension = "txt" if output_type == "TXT" else "html"
            sequence = passages.index(passage) + 1

            filename = (
                f"{sequence:02d}_{book.replace(' ', '_')}_{chapter}_"
                f"{start_verse}-{end_verse}_{translation}.{extension}"
            )

            output_file = OUTPUT_DIR / filename

            # Build output content
            if output_type == "TXT":
                lines = [title]
                if event:
                    lines.append(event)

                for verse, text in results:
                    lines.append(f"{verse} {text}")

                content = "\n".join(lines) + "\n"

            else:
                lines = [f"<strong>{escape(title)}</strong><br>"]
                if event:
                    lines.append(f"<em>{escape(event)}</em><br>")

                for verse, text in results:
                    lines.append(
                        f"<p><strong>{verse}</strong> "
                        f"{escape(text)}</p>"
                    )

                content = "\n".join(lines) + "\n"

            output_file.write_text(content, encoding="utf-8")
            print(f"\nSaved: {output_file}")
            
    # Save combined HTML files
    for translation, lines in combined_documents.items():
        lines.extend(["</body>", "</html>"])

        safe_title = document_title.replace(" ", "_")
        filename = f"{safe_title}_{translation}.html"

        output_file = OUTPUT_DIR / filename
        output_file.write_text(
            "\n".join(lines) + "\n",
            encoding="utf-8"
        )

        print(f"\nCombined file saved: {output_file}")

if __name__ == "__main__":
    main()            
