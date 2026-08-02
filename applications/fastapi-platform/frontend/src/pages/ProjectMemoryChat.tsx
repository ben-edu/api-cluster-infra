import { FormEvent, useMemo, useState } from "react";

type ChatMessage = {
  role: "user" | "assistant";
  content: string;
  meta?: {
    intent?: string;
    retrieved_sections?: string[];
    provider?: string;
  };
};

type AssistantResponse = {
  project_id: string;
  provider: string;
  intent: string;
  message: string;
  answer: string;
  retrieved_sections: string[];
};

const PROJECT_ID = "b5a3d80f-e5cd-422c-9fa3-132f30969028";

export default function ProjectMemoryChat() {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      role: "assistant",
      content:
        "Bonjour. Je suis connecté à la mémoire projet. Pose-moi une question sur le projet AFPA DevOps Infrastructure.",
      meta: {
        provider: "deepseek",
      },
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const apiBase = useMemo(() => "/api/v1", []);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    const question = input.trim();
    if (!question || loading) return;

    const userMessage: ChatMessage = {
      role: "user",
      content: question,
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setLoading(true);

    try {
      const response = await fetch(
        `${apiBase}/ai/assistant/${PROJECT_ID}`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            message: question,
          }),
        },
      );

      if (!response.ok) {
        const text = await response.text();
        throw new Error(`HTTP ${response.status} - ${text}`);
      }

      const data: AssistantResponse = await response.json();

      const assistantMessage: ChatMessage = {
        role: "assistant",
        content: data.answer,
        meta: {
          intent: data.intent,
          retrieved_sections: data.retrieved_sections,
          provider: data.provider,
        },
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (error) {
      const message =
        error instanceof Error
          ? error.message
          : "Unknown error while calling assistant";

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: `Erreur lors de l'appel à l'assistant : ${message}`,
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={styles.page}>
      <div style={styles.container}>
        <header style={styles.header}>
          <h1 style={styles.title}>Project Memory Chat</h1>
          <p style={styles.subtitle}>
            Interface de chat connectée à la mémoire projet AFPA
          </p>
        </header>

        <div style={styles.chatBox}>
          {messages.map((message, index) => (
            <div
              key={index}
              style={{
                ...styles.messageRow,
                justifyContent:
                  message.role === "user" ? "flex-end" : "flex-start",
              }}
            >
              <div
                style={{
                  ...styles.messageBubble,
                  ...(message.role === "user"
                    ? styles.userBubble
                    : styles.assistantBubble),
                }}
              >
                <div style={styles.messageRole}>
                  {message.role === "user" ? "Vous" : "Assistant"}
                </div>

                <div style={styles.messageContent}>{message.content}</div>

                {message.meta && (
                  <div style={styles.metaBox}>
                    {message.meta.provider && (
                      <div>
                        <strong>Provider:</strong> {message.meta.provider}
                      </div>
                    )}
                    {message.meta.intent && (
                      <div>
                        <strong>Intent:</strong> {message.meta.intent}
                      </div>
                    )}
                    {message.meta.retrieved_sections &&
                      message.meta.retrieved_sections.length > 0 && (
                        <div>
                          <strong>Retrieved:</strong>{" "}
                          {message.meta.retrieved_sections.join(", ")}
                        </div>
                      )}
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>

        <form onSubmit={handleSubmit} style={styles.form}>
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Pose une question sur le projet..."
            style={styles.textarea}
            rows={4}
          />
          <button type="submit" disabled={loading || !input.trim()} style={styles.button}>
            {loading ? "Envoi..." : "Envoyer"}
          </button>
        </form>
      </div>
    </div>
  );
}

const styles: Record<string, React.CSSProperties> = {
  page: {
    minHeight: "100vh",
    background: "#0b1020",
    color: "#e5e7eb",
    padding: "24px",
    boxSizing: "border-box",
  },
  container: {
    maxWidth: "960px",
    margin: "0 auto",
    display: "flex",
    flexDirection: "column",
    gap: "16px",
  },
  header: {
    marginBottom: "8px",
  },
  title: {
    margin: 0,
    fontSize: "28px",
  },
  subtitle: {
    margin: "8px 0 0 0",
    color: "#9ca3af",
  },
  chatBox: {
    background: "#111827",
    border: "1px solid #1f2937",
    borderRadius: "16px",
    padding: "16px",
    minHeight: "480px",
    display: "flex",
    flexDirection: "column",
    gap: "12px",
  },
  messageRow: {
    display: "flex",
    width: "100%",
  },
  messageBubble: {
    maxWidth: "80%",
    borderRadius: "14px",
    padding: "12px 14px",
    whiteSpace: "pre-wrap",
    lineHeight: 1.5,
  },
  userBubble: {
    background: "#2563eb",
    color: "white",
  },
  assistantBubble: {
    background: "#1f2937",
    color: "#e5e7eb",
  },
  messageRole: {
    fontSize: "12px",
    opacity: 0.8,
    marginBottom: "6px",
    fontWeight: 700,
  },
  messageContent: {
    fontSize: "15px",
  },
  metaBox: {
    marginTop: "10px",
    paddingTop: "8px",
    borderTop: "1px solid rgba(255,255,255,0.12)",
    fontSize: "12px",
    opacity: 0.9,
    display: "flex",
    flexDirection: "column",
    gap: "4px",
  },
  form: {
    display: "flex",
    flexDirection: "column",
    gap: "12px",
  },
  textarea: {
    width: "100%",
    borderRadius: "12px",
    border: "1px solid #374151",
    background: "#111827",
    color: "#e5e7eb",
    padding: "12px",
    fontSize: "15px",
    resize: "vertical",
    boxSizing: "border-box",
  },
  button: {
    alignSelf: "flex-end",
    padding: "10px 18px",
    borderRadius: "10px",
    border: "none",
    background: "#2563eb",
    color: "white",
    fontWeight: 700,
    cursor: "pointer",
  },
};
