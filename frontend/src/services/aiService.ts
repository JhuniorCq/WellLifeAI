import type { ChatRequest, ChatResponse, ApprovalRequest } from "../types/ai";

const API_URL = import.meta.env.VITE_API_URL;

export async function sendMessage(data: ChatRequest): Promise<ChatResponse> {
  try {
    const response = await fetch(`${API_URL}/ai/chat`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(data),
    });

    const result = await response.json();

    if (!response.ok) {
      throw new Error(result.detail || "No se pudo enviar el mensaje.");
    }

    return result;
  } catch (error) {
    if (error instanceof Error) {
      throw error;
    }

    throw new Error("Error de conexión con el servidor.");
  }
}

export async function respondToApproval(
  data: ApprovalRequest,
): Promise<ChatResponse> {
  try {
    const response = await fetch(`${API_URL}/ai/approval`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(data),
    });

    const result = await response.json();

    if (!response.ok) {
      throw new Error(result.detail || "No se pudo procesar la aprobación.");
    }

    return result;
  } catch (error) {
    if (error instanceof Error) {
      throw error;
    }

    throw new Error("Error de conexión con el servidor.");
  }
}
