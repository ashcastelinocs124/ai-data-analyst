import type { UploadResponse, AnalysisResult, ChatMessage, SessionState } from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function createSession(): Promise<{ session_id: string }> {
  const res = await fetch(`${API_BASE}/api/session`, { method: "POST" });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function uploadFile(file: File): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append("file", file);
  const res = await fetch(`${API_BASE}/api/upload`, { method: "POST", body: formData });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function analyzeSession(sessionId: string): Promise<AnalysisResult> {
  const res = await fetch(`${API_BASE}/api/analyze/${sessionId}`, { method: "POST" });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function askQuestion(sessionId: string, query: string): Promise<ChatMessage> {
  const res = await fetch(`${API_BASE}/api/ask/${sessionId}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query }),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function getSession(sessionId: string): Promise<SessionState> {
  const res = await fetch(`${API_BASE}/api/session/${sessionId}`);
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export function chartUrl(sessionId: string, filename: string): string {
  return `${API_BASE}/api/charts/${sessionId}/${filename}`;
}
