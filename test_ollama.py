
import requests
import json

URL = "http://localhost:11434/api/generate"
MODEL = "Gemma3:latest"

prompt = """
You are a Bible reference assistant.

Find the Gospel references for:
1. Jesus praying in the Garden of Gethsemane.
2. Jesus being arrested in the garden.

You MUST return a JSON object containing a key named "passages".

The value of "passages" must be an array of objects.
Each object must have these six fields:
- book (string)
- chapter (integer)
- start_verse (integer)
- end_verse (integer)
- event (string)

Include all four Gospels where applicable.
Do not return an empty object.
Do not include explanations or Markdown.

Include all relevant Gospel accounts.
Return valid JSON only.
"""

payload = {
    "model": MODEL,
    "prompt": prompt,
    "format": "json",
    "stream": False
}

response = requests.post(URL, json=payload)
response.raise_for_status()

result = response.json()

# Convert Ollama's response into Python data
passages = json.loads(result["response"])


print("\nRaw Ollama response:\n")
print(result["response"])

print("\nParsed JSON:\n")
passages = json.loads(result["response"])
print(json.dumps(passages, indent=4))

