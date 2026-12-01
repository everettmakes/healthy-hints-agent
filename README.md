# Healthy Hints Agent

**A Google ADK agent that reads the ingredients on a food label and says, line by line, whether each one is healthy.**

Ask it about a product. It uploads the photo to Cloud Storage, extracts the label text with Cloud Vision OCR, and uses Gemini to assess each ingredient.

```
You:   Is the cake healthy?
Agent: [upload_image("cake.jpg")] → [read_ingredients("cake.jpg")]
       <ingredient>: healthy / not healthy, one line each
```

---

## How it works

```mermaid
flowchart LR
    U["User asks about<br/>'salad' or 'cake'"] --> A["ADK agent<br/>(Gemini)"]
    A -->|tool 1| S["upload_image<br/>→ Cloud Storage"]
    A -->|tool 2| V["read_ingredients<br/>→ Cloud Vision OCR"]
    V --> A
    A --> R["One line per ingredient:<br/>healthy or not"]
```

The agent has two tools and a fixed plan:

| Step | Tool | Google Cloud service | What it does |
|---|---|---|---|
| 1 | `upload_image` | Cloud Storage | Uploads the photo from `images/` to a bucket |
| 2 | `read_ingredients` | Cloud Vision (`text_detection`) | Runs OCR and returns the label text |
| 3 | (model) | Gemini via ADK | Assesses each ingredient in one line |

Both tools check that the file exists first and return a helpful message if it doesn't, so the agent never crashes on a bad file name.

## Project structure

```
healthy-hints-agent/
├── agent.py          # Tools + root_agent definition
├── __init__.py       # Exposes the agent to ADK
├── images/
│   ├── salad.jpg     # Sample ingredient labels
│   └── cake.jpg
└── requirements.txt
```

## Running it

**Prerequisites:** Python 3.10+, a Google Cloud project with the **Cloud Vision API** and **Cloud Storage** enabled, and a bucket you can write to.

```bash
# 1. Install
python -m venv .venv && source .venv/bin/activate
pip install google-adk -r requirements.txt

# 2. Authenticate with Google Cloud
gcloud auth application-default login

# 3. Configure Gemini (create a .env file in this folder)
#    Either an API key:
GOOGLE_API_KEY=your-key
#    or Vertex AI:
GOOGLE_GENAI_USE_VERTEXAI=TRUE
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=your-region

# 4. Point BUCKET_NAME in agent.py at your own bucket, then
#    run the ADK dev UI from the parent folder
cd .. && adk web
```

Select the agent in the UI and ask *"Is the salad healthy?"*

## Limitations and next steps

- **Two sample images.** The agent only maps "salad" and "cake" to files in `images/`. Next: accept any uploaded photo.
- **No evaluation yet.** The healthiness judgements are not yet scored against a labelled set. Next: build a small labelled set of ingredient lists and measure agreement.
- **Hard-coded bucket.** `BUCKET_NAME` should move to an environment variable.
- **Not deployed.** Next: containerise and deploy to Cloud Run.

## Tech

Google ADK · Gemini · Cloud Vision API · Cloud Storage · Python
