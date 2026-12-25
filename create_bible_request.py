
from pathlib import Path

OUTPUT_FILE = Path("bible_request.txt")

print("\nBible Research Request")
print("----------------------")
print("Enter the subject or question you want to research.")
print("You can enter multiple lines. Enter a blank line to finish.\n")

lines = []

while True:
    line = input()
    if not line.strip():
        if lines:
            break
        continue
    lines.append(line)

if not lines:
    print("No request entered. Nothing created.")
    raise SystemExit

subject = "\n".join(lines)

request = f"""Identify the principal Scripture passages concerning:

{subject}

Requirements:

1. Use the Catholic biblical canon.
2. Include all important relevant passages, not just the most familiar ones.
3. Include complete verse ranges necessary to understand each passage.
4. Include supporting passages from other books where appropriate.
5. Organize passages chronologically or logically, as appropriate.
6. Avoid unnecessary duplication.
7. Use the Douay-Rheims (DRA) translation references.
8. Include a brief description of each passage.
9. Review the references for accuracy and completeness.

Output:

Provide valid JSON compatible with process_json_verses.py.

Use this structure:

{{
  "title": "Research Subject",
  "translation": "DRA",
  "passages": [
    {{
      "book": "Book Name",
      "chapter": 1,
      "start_verse": 1,
      "end_verse": 3,
      "event": "Brief description"
    }}
  ]
}}

Return the JSON without commentary inside the JSON structure.
"""

# OUTPUT_FILE.write_text(request, encoding="utf-8")


# print(f"\nRequest saved to: {OUTPUT_FILE.resolve()}")

# Clear screen and print output
print("\033c",end="")
print(request)

