## Live url : https://langchain-pdf-chat-bot.streamlit.app/

# 📄 PDF Q&A Bot

A small web app that lets you upload a PDF and ask questions about it. The
answers come only from the document — if something is not in the PDF, the bot
says so instead of guessing.

Built across our sessions:
**RAG** (the idea) → **LangChain** (clean code) → **Streamlit** (a web face) →
**GitHub + Streamlit Cloud** (a permanent link) → **a guardrail** (safe input).

## How it works

1. You upload a PDF.
2. The app splits it into chunks and turns each chunk into an embedding (FAISS).
3. When you ask a question, it finds the 3 closest chunks.
4. Those chunks plus your question go to Gemini, which answers from them only.

## Run it locally

```bash
pip install -r requirements.txt

# add your key
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
# then edit secrets.toml and paste your Gemini key

streamlit run app.py
```

## Deploy it (permanent link)

1. Push this folder to a public GitHub repo.
2. Go to [share.streamlit.io](https://share.streamlit.io), connect the repo, and
   pick `app.py`.
3. In the app's **Secrets** box, paste:
   ```
   GOOGLE_API_KEY = "your-gemini-api-key-here"
   ```
4. Deploy. You get a permanent public URL.

## Safety

`validate_question()` in `app.py` is an input guardrail: it checks every
question before sending it to the model — blocks empty, too-short, too-long,
and instruction-override (prompt-injection) input.

## Note

The API key lives in `.streamlit/secrets.toml`, which is in `.gitignore` and is
**never** pushed to GitHub. Only the example file is committed.
