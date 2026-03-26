# Context AI — Chat With Your Documents Using AI

A private, self-hosted AI chatbot that reads your PDFs, Word documents, and websites —
and answers questions from them instantly.

No monthly subscription. No data stored in the cloud. You own the code.

---

## What It Does

Upload any PDF, Word document, or paste a website URL. Context AI turns it into a
searchable knowledge base you can have a conversation with.

**Real examples:**
- Upload a 60-page contract → ask *"What are the termination clauses?"*
- Paste your company website → ask *"What services do you offer?"*
- Upload 10 research papers → ask *"What do these agree on?"*
- Upload an employee handbook → ask *"How many sick days am I entitled to?"*

Every answer cites the exact document and page it came from.

---

## What's Included

```
rag-chatbot/
├── app.py                  ← Main chatbot UI
├── rag/
│   ├── ingestor.py         ← Loads and chunks documents
│   ├── embedder.py         ← Creates and stores embeddings
│   └── chain.py            ← Connects retrieval to the LLM
├── demo_docs/
│   ├── employee_handbook.pdf            ← Sample doc to test with
│   ├── saas_subscription_agreement.pdf  ← Sample doc to test with
│   └── DEMO_QUESTIONS.txt               ← Copy-paste questions to try
├── data/                   ← Drop your own documents here
├── .env.example            ← API key template
├── requirements.txt
└── README.md
```

---

## Requirements

- Python 3.9 or higher
- An API key from one of these providers (pick one):
  - **OpenAI** — [platform.openai.com/api-keys](https://platform.openai.com/api-keys) (~$0.01-0.05 per conversation)
  - **Anthropic** — [console.anthropic.com](https://console.anthropic.com)
  - **Ollama** — free, runs entirely offline ([ollama.ai](https://ollama.ai))
- Basic comfort running terminal commands (every step is explained below)

---

## Setup

### Step 1 — Unzip and open a terminal

Unzip the downloaded file. Open your terminal (Mac/Linux) or Command Prompt (Windows)
and navigate into the project folder:

```bash
cd rag-chatbot
```

### Step 2 — Create a virtual environment

This keeps the project's dependencies isolated from the rest of your system.

```bash
python -m venv venv
```

Activate it:

```bash
# Mac / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

You'll know it's active when you see `(venv)` at the start of your prompt.

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

This takes 1-2 minutes on first run.

### Step 4 — Configure your API key

Copy the example config file:

```bash
cp .env.example .env
```

Open `.env` in any text editor and fill in your key. See the
[Choosing a Provider](#choosing-a-provider) section below for which lines to fill in.

### Step 5 — Run the app

```bash
streamlit run app.py
```

Your browser opens automatically at `http://localhost:8501`.

---

## Choosing a Provider

Open your `.env` file and set it up for your chosen provider.

### Option A — OpenAI (recommended for beginners)

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-your-key-here
```

Uses GPT-4o. Costs roughly $0.01-0.05 per conversation depending on document size.
Get a key at [platform.openai.com/api-keys](https://platform.openai.com/api-keys).

### Option B — Anthropic Claude

```env
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

Install the extra package:

```bash
pip install langchain-anthropic
```

Get a key at [console.anthropic.com](https://console.anthropic.com).

### Option C — Ollama (free, fully offline)

Ollama runs open-source models locally on your machine. No API key, no costs,
no data leaves your computer.

**Install Ollama:** download from [ollama.ai](https://ollama.ai) and run the installer.

**Pull a model** (do this once):

```bash
ollama pull llama3
```

**Set your `.env`:**

```env
LLM_PROVIDER=ollama
OLLAMA_MODEL=llama3
```

Install the extra package:

```bash
pip install langchain-ollama
```

> Note: Ollama requires a reasonably modern machine. For best results use at least
> 16GB RAM. Responses will be slower than cloud providers.

---

## How to Use It

### Adding Your Documents

In the **left sidebar**:

1. **Upload files** — drag and drop PDFs or Word (.docx) files, or click Browse
2. **Or paste URLs** — one URL per line (public pages only)
3. Click **Ingest Documents**
4. Wait for the green confirmation — usually 10-30 seconds

### Chatting

Type your question in the box at the bottom of the screen. Context AI will:

- Answer based only on your documents
- Show which document and page the answer came from
- Say "I couldn't find that information" if the answer isn't in your docs
  (this is intentional — it won't make things up)

### Tips for Better Results

- Be specific: "What is the refund policy for damaged goods?" works better than "tell me about refunds"
- You can ingest multiple documents at once — Context AI will search across all of them
- To start fresh, click "Clear All Documents" in the sidebar and re-ingest

---

## Try the Demo Docs

The `demo_docs/` folder contains two sample documents and a question cheat sheet.

1. Open the sidebar and upload both PDFs from `demo_docs/`
2. Click Ingest Documents
3. Open `demo_docs/DEMO_QUESTIONS.txt` and copy-paste any of the sample questions

This is the fastest way to verify everything is working before loading your own documents.

---

## Supported File Types

| Type | Extensions | Notes |
|------|-----------|-------|
| PDF | `.pdf` | Text-based PDFs work best |
| Word | `.docx` | Full support including tables |
| Websites | Any `https://` URL | Public pages only |

### Scanned PDFs (image-based)

If your PDF is a scanned image rather than a text-based file, you will need OCR support.

Install Tesseract on your system:

```bash
# Mac
brew install tesseract

# Ubuntu / Debian
sudo apt install tesseract-ocr

# Windows — download from:
# https://github.com/UB-Mannheim/tesseract/wiki
```

Then install the Python wrapper:

```bash
pip install pytesseract
```

---

## Privacy

- Documents are processed locally on your machine
- The only data sent externally is your query plus the most relevant text chunks
  to your chosen LLM provider to generate an answer
- If you use Ollama, nothing leaves your machine at all
- Your indexed documents live in the `vectorstore/` folder on your computer
- To delete all indexed data, delete the `vectorstore/` folder

---

## Troubleshooting

**"No module named X"**
Make sure your virtual environment is activated (`source venv/bin/activate`) and
run `pip install -r requirements.txt` again.

**"Invalid API key"**
Check your `.env` file. There should be no spaces around the `=` sign.
OpenAI keys start with `sk-`, Anthropic keys with `sk-ant-`.

**Ingested documents but chat box does not appear**
Wait a moment and refresh the page. If it persists, click "Clear All Documents"
and re-ingest.

**Slow responses**
Normal for the first query after ingesting a large document. Subsequent queries
are faster. If using Ollama, response speed depends on your machine's hardware.

**Port already in use**
```bash
streamlit run app.py --server.port 8502
```

**Scanned PDF returns no useful answers**
The PDF is likely image-based. Follow the OCR setup instructions above.

---

## Customising the Code

The codebase is intentionally simple and well-commented. Common things to change:

**Change the number of retrieved chunks** (more = broader answers, slower and costlier):
In `rag/chain.py`, change `"k": 5` to your preferred number.

**Change the chunk size** (larger = more context per chunk):
In `rag/ingestor.py`, adjust `chunk_size=1000` and `chunk_overlap=150`.

**Edit the system prompt** (change how the assistant responds):
In `rag/chain.py`, edit the `PROMPT_TEMPLATE` string at the top of the file.

---

## License

Personal and commercial use permitted. You may use this in client projects and
internal tools. You may not resell this toolkit as a standalone product.

---

## Support

Stuck on setup? Email **[your-email@example.com]** — response within 48 hours.