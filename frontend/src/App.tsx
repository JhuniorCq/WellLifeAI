import { useState, useRef, useEffect, type FormEvent } from "react";
import ChatMessage from "./components/chat/ChatMessage";
import ProposalCard from "./components/chat/ProposalCard";
import { sendMessage, respondToApproval } from "./services/aiService";
import type { WellnessProposal } from "./types/ai";

interface Message {
  id: number;
  content: string;
  role: "user" | "assistant";
}

function App() {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: 1,
      role: "assistant",
      content:
        "¡Hola! Soy WellLife AI. Puedo ayudarte a analizar tus hábitos, establecer objetivos de bienestar y revisar tu progreso. ¿Qué te gustaría consultar?",
    },
  ]);

  const [input, setInput] = useState("");
  const [threadId, setThreadId] = useState<string | null>(null);
  const [proposal, setProposal] = useState<WellnessProposal | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const messagesEndRef = useRef<HTMLDivElement | null>(null);

  async function handleSendMessage(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    const message = input.trim();

    if (!message || loading || proposal) return;

    setError("");
    setInput("");

    setMessages((previous) => [
      ...previous,
      {
        id: Date.now(),
        role: "user",
        content: message,
      },
    ]);

    setLoading(true);

    try {
      const result = await sendMessage({
        message,
        ...(threadId ? { thread_id: threadId } : {}),
      });

      setThreadId(result.thread_id);

      if (result.status === "pending_approval" && result.pending_approval) {
        setProposal(result.pending_approval);
      } else {
        setMessages((previous) => [
          ...previous,
          {
            id: Date.now() + 1,
            role: "assistant",
            content: result.response,
          },
        ]);
      }
    } catch (error) {
      setError(
        error instanceof Error
          ? error.message
          : "Ocurrió un error al enviar el mensaje.",
      );
    } finally {
      setLoading(false);
    }
  }

  async function handleApproval(decision: "approved" | "rejected") {
    if (!threadId || loading) return;

    setLoading(true);
    setError("");

    try {
      const result = await respondToApproval({
        thread_id: threadId,
        decision,
      });

      setProposal(null);

      setMessages((previous) => [
        ...previous,
        {
          id: Date.now(),
          role: "assistant",
          content: result.response,
        },
      ]);
    } catch (error) {
      setError(
        error instanceof Error
          ? error.message
          : "No se pudo procesar la decisión.",
      );
    } finally {
      setLoading(false);
    }
  }

  const handleNewConversation = () => {
    setMessages([
      {
        id: 1,
        role: "assistant",
        content:
          "¡Hola! Soy WellLife AI. Puedo ayudarte a analizar tus hábitos, establecer objetivos de bienestar y revisar tu progreso. ¿Qué te gustaría consultar?",
      },
    ]);

    setThreadId(null);
    setProposal(null);
    setError("");
    setInput("");
  };

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, proposal, loading]);

  return (
    <div className="min-h-screen bg-slate-100">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-5xl items-center gap-3 px-5 py-4">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-emerald-100 text-2xl">
            🌿
          </div>

          <div>
            <h1 className="text-xl font-bold text-slate-800">WellLife AI</h1>
            <p className="text-xs text-slate-500">
              Tu asistente de hábitos saludables
            </p>
          </div>

          <button
            type="button"
            onClick={handleNewConversation}
            disabled={loading || proposal !== null}
            className="rounded-lg border border-emerald-200 px-3 py-2 ml-auto text-sm font-medium text-emerald-700 transition hover:bg-emerald-50 disabled:cursor-not-allowed disabled:opacity-50"
          >
            + Nueva conversación
          </button>
        </div>
      </header>

      <main className="mx-auto max-w-3xl px-4 py-8">
        <section className="flex min-h-[75vh] flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
          <div className="border-b border-slate-200 px-5 py-4">
            <h2 className="font-semibold text-slate-800">Conversación</h2>
            <p className="text-xs text-slate-500">
              Consulta tus hábitos y objetivos de bienestar.
            </p>
          </div>

          <div className="flex-1 space-y-5 overflow-y-auto p-5">
            {messages.map((message) => (
              <ChatMessage
                key={message.id}
                content={message.content}
                role={message.role}
              />
            ))}

            {proposal && (
              <ProposalCard
                proposal={proposal}
                onApprove={() => handleApproval("approved")}
                onReject={() => handleApproval("rejected")}
                loading={loading}
              />
            )}

            {loading && (
              <div className="flex justify-start">
                <div className="flex items-center gap-3 rounded-2xl rounded-bl-sm border border-slate-200 bg-white px-4 py-3">
                  <div className="flex gap-1">
                    <span className="h-2 w-2 animate-bounce rounded-full bg-emerald-500 [animation-delay:-0.3s]" />
                    <span className="h-2 w-2 animate-bounce rounded-full bg-emerald-500 [animation-delay:-0.15s]" />
                    <span className="h-2 w-2 animate-bounce rounded-full bg-emerald-500" />
                  </div>

                  <span className="text-xs text-slate-500">
                    WellLife AI está pensando...
                  </span>
                </div>
              </div>
            )}

            {error && (
              <div className="rounded-lg bg-red-50 p-3 text-sm text-red-700">
                {error}
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          <form
            onSubmit={handleSendMessage}
            className="flex gap-3 border-t border-slate-200 p-4"
          >
            <input
              type="text"
              value={input}
              onChange={(event) => setInput(event.target.value)}
              disabled={loading || !!proposal}
              placeholder={
                proposal
                  ? "Responde primero a la propuesta..."
                  : "Escribe tu mensaje..."
              }
              className="min-w-0 flex-1 rounded-xl border border-slate-300 px-4 py-3 text-sm outline-none focus:border-emerald-500 focus:ring-2 focus:ring-emerald-100 disabled:bg-slate-100"
            />

            <button
              type="submit"
              disabled={loading || !!proposal || !input.trim()}
              className="rounded-xl bg-emerald-600 px-5 py-3 text-sm font-semibold text-white hover:bg-emerald-700 disabled:cursor-not-allowed disabled:opacity-50"
            >
              Enviar
            </button>
          </form>
        </section>

        <p className="mt-4 text-center text-xs text-slate-500">
          WellLife AI ofrece orientación sobre hábitos saludables y no sustituye
          la atención profesional.
        </p>
      </main>
    </div>
  );
}

export default App;
