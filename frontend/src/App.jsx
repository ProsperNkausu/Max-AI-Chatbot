import { useEffect, useMemo, useRef, useState } from "react";
import { Bot, Globe2, RotateCcw, Send, UserRound } from "lucide-react";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:5000";

const starterMessages = [
  {
    role: "assistant",
    content:
      "Hi, I am Max. Ask me about a topic, product, company, or current event and I will search online while keeping our conversation context.",
    sources: [],
  },
];

function getSessionId() {
  const existing = window.localStorage.getItem("max-ai-session-id");
  if (existing) return existing;

  const next =
    crypto.randomUUID?.() || `max-${Date.now()}-${Math.random().toString(16).slice(2)}`;
  window.localStorage.setItem("max-ai-session-id", next);
  return next;
}

function App() {
  const [messages, setMessages] = useState(starterMessages);
  const [input, setInput] = useState("");
  const [isSending, setIsSending] = useState(false);
  const [error, setError] = useState("");
  const sessionId = useMemo(getSessionId, []);
  const inputRef = useRef(null);
  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages, isSending]);

  async function sendMessage(event) {
    event.preventDefault();
    const trimmed = input.trim();

    if (!trimmed || isSending) return;

    setError("");
    setInput("");
    setIsSending(true);
    setMessages((current) => [...current, { role: "user", content: trimmed, sources: [] }]);

    try {
      const response = await fetch(`${API_BASE_URL}/api/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: trimmed, sessionId }),
      });

      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Unable to send message.");

      setMessages((current) => [
        ...current,
        { role: "assistant", content: data.answer, sources: data.sources || [] },
      ]);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setIsSending(false);
      requestAnimationFrame(() => inputRef.current?.focus());
    }
  }

  async function clearChat() {
    setMessages(starterMessages);
    setError("");
    await fetch(`${API_BASE_URL}/api/chat/${sessionId}`, { method: "DELETE" }).catch(() => {});
  }

  return (
    <main className="app-shell">
      <section className="chat-layout" aria-label="Max AI Chatbot">
        <header className="topbar">
          <div className="brand">
            <span className="brand-mark" aria-hidden="true">
              <Bot size={24} />
            </span>
            <div>
              <h1>Max AI Chatbot</h1>
              <p>Context-aware chat with online retrieval</p>
            </div>
          </div>
          <button className="icon-button" type="button" onClick={clearChat} aria-label="Clear chat">
            <RotateCcw size={18} />
          </button>
        </header>

        <div className="messages" aria-live="polite">
          {messages.map((message, index) => (
            <article className={`message ${message.role}`} key={`${message.role}-${index}`}>
              <div className="avatar" aria-hidden="true">
                {message.role === "assistant" ? <Bot size={18} /> : <UserRound size={18} />}
              </div>
              <div className="bubble">
                <p>{message.content}</p>
                {message.sources?.length > 0 && (
                  <div className="sources">
                    {message.sources.slice(0, 3).map((source) => (
                      <a href={source.url} target="_blank" rel="noreferrer" key={source.url}>
                        <Globe2 size={13} />
                        <span>{source.title}</span>
                      </a>
                    ))}
                  </div>
                )}
              </div>
            </article>
          ))}

          {isSending && (
            <article className="message assistant">
              <div className="avatar" aria-hidden="true">
                <Bot size={18} />
              </div>
              <div className="bubble typing">
                <span />
                <span />
                <span />
              </div>
            </article>
          )}
          <div ref={messagesEndRef} />
        </div>

        {error && <div className="error">{error}</div>}

        <form className="composer" onSubmit={sendMessage}>
          <input
            ref={inputRef}
            type="text"
            value={input}
            onChange={(event) => setInput(event.target.value)}
            placeholder="Ask Max anything..."
            aria-label="Message"
          />
          <button type="submit" disabled={!input.trim() || isSending} aria-label="Send message">
            <Send size={18} />
          </button>
        </form>
      </section>
    </main>
  );
}

export default App;
