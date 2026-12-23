

import sqlite3

DB_FILE = "bible.db"
TRANSLATION = "DRA"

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


# Test retrieval
book = "Matthew"
chapter = 26
start_verse = 36
end_verse = 46

print(f"\n{book} {chapter}:{start_verse}-{end_verse}\n")

verses = get_passage(book, chapter, start_verse, end_verse)

for verse_number, text in verses:
    print(f"{verse_number}. {text}")
    
print(f"\nVerses retrieved: {len(verses)}")
