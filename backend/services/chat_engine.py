import os

from openai import OpenAI

from services.search import SearchClient


class ChatEngine:
    def __init__(self):
        self.search_client = SearchClient()
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.openai_model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.openai_client = OpenAI(api_key=self.openai_api_key) if self.openai_api_key else None

    def reply(self, message, history):
        sources = self.search_client.search(message)

        if self.openai_client:
            answer = self._openai_reply(message=message, history=history, sources=sources)
        else:
            answer = self._local_reply(message=message, history=history, sources=sources)

        return {"answer": answer, "sources": sources}

    def _openai_reply(self, message, history, sources):
        context = "\n".join(
            f"- {item['title']}: {item['snippet']} ({item['url']})" for item in sources
        )

        messages = [
            {
                "role": "system",
                "content": (
                    "You are Max, a concise AI assistant. Use the recent conversation and "
                    "web context when relevant. If the web context is weak, say what is known "
                    "and ask a focused follow-up."
                ),
            },
            *history[-10:],
            {
                "role": "user",
                "content": f"Question: {message}\n\nWeb context:\n{context or 'No web context found.'}",
            },
        ]

        response = self.openai_client.chat.completions.create(
            model=self.openai_model,
            messages=messages,
            temperature=0.4,
        )
        return response.choices[0].message.content.strip()

    def _local_reply(self, message, history, sources):
        recent_topic = self._recent_user_topic(history)
        normalized_message = message.lower()

        if sources:
            source_lines = []
            for index, source in enumerate(sources[:3], start=1):
                source_lines.append(f"{index}. {source['title']}: {source['snippet']}")

            prefix = "Based on current web results"
            if recent_topic:
                prefix += f" and our recent discussion about {recent_topic}"

            return (
                f"{prefix}, here is what I found:\n\n"
                + "\n".join(source_lines)
                + "\n\nAdd an OpenAI API key to generate a fuller AI-written response from these results."
            )

        known_answer = self._known_topic_answer(normalized_message)
        if known_answer:
            return (
                f"{known_answer}\n\n"
                "I could not attach live web sources for this answer, so treat it as general context. "
                "Add an OpenAI API key for richer AI responses when retrieval is limited."
            )

        if recent_topic:
            return (
                f"I do not have strong web results for that yet. From our recent context about "
                f"{recent_topic}, please add one more detail and I can narrow the answer."
            )

        return (
            "I could not retrieve useful online information for that request. Try asking with a "
            "more specific topic, name, or date."
        )

    def _recent_user_topic(self, history):
        for item in reversed(history):
            if item.get("role") == "user":
                content = item.get("content", "").strip()
                return content[:80]
        return ""

    def _known_topic_answer(self, normalized_message):
        if "flask" in normalized_message:
            return (
                "Flask is a lightweight Python web framework used to build APIs and web apps. "
                "In this project, Flask powers the `/api/chat` endpoint, stores recent messages "
                "per session, and connects each user question to the retrieval and response logic."
            )

        if "react" in normalized_message:
            return (
                "React is a JavaScript library for building interactive user interfaces. In this "
                "project, React renders the chat screen, manages the browser session ID, sends "
                "messages to Flask, and displays responses with sources."
            )

        if "max ai" in normalized_message or "chatbot" in normalized_message:
            return (
                "Max AI Chatbot is structured as a Flask API plus a React client. The MVP supports "
                "chat history, session context, online retrieval, source display, and optional "
                "OpenAI-backed answer generation."
            )

        return ""
