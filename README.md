# Max AI Chatbot

Max AI Chatbot is an MVP AI chat application built with Python Flask and React. It keeps conversational context per browser session and can retrieve online information to ground responses.

## Features

- React chat interface with message history, loading states, and source chips
- Flask API with session-based conversation memory
- Online search retrieval using DuckDuckGo HTML results
- Optional OpenAI-powered answers when `OPENAI_API_KEY` is configured
- Local fallback answer generation when no AI API key is available

## Project Structure

```text
backend/
  app.py
  requirements.txt
  services/
    chat_engine.py
    search.py
frontend/
  index.html
  package.json
  src/
    App.jsx
    App.css
    main.jsx
```

## Backend Setup

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

The backend runs on `http://127.0.0.1:5000`.

Optional AI provider:

```bash
copy backend\.env.example backend\.env
```

Then edit `backend\.env` with your local `OPENAI_API_KEY`.

Without `OPENAI_API_KEY`, the app still works by summarizing retrieved web snippets and recent conversation context.

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

The frontend runs on `http://127.0.0.1:5173`.

## API

`POST /api/chat`

```json
{
  "message": "What is Flask used for?",
  "sessionId": "browser-generated-id"
}
```

Response:

```json
{
  "answer": "Flask is a lightweight Python web framework...",
  "sessionId": "browser-generated-id",
  "sources": [
    {
      "title": "Flask Documentation",
      "url": "https://flask.palletsprojects.com/",
      "snippet": "..."
    }
  ]
}
```
