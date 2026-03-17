"use client";

import { useState, useEffect, useCallback } from "react";
import FileUploader from "@/components/FileUploader";
import ChatPanel from "@/components/ChatPanel";
import StatusBar from "@/components/StatusBar";
import { uploadFile, analyzeSession, askQuestion } from "@/lib/api";
import { connectWebSocket } from "@/lib/ws";
import type { ChatMessage } from "@/lib/types";

export default function Home() {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [uploadedFiles, setUploadedFiles] = useState<{ filename: string; file_type: string }[]>([]);
  const [isUploading, setIsUploading] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [status, setStatus] = useState<string | null>(null);
  const [wsConnected, setWsConnected] = useState(false);

  useEffect(() => {
    if (!sessionId) return;
    const ws = connectWebSocket(sessionId, (msg) => setStatus(msg));
    ws.onopen = () => setWsConnected(true);
    ws.onclose = () => setWsConnected(false);
    return () => ws.close();
  }, [sessionId]);

  const handleUpload = useCallback(async (file: File) => {
    setIsUploading(true);
    setStatus("Uploading file...");
    try {
      const result = await uploadFile(file);
      setSessionId(result.session_id);
      setUploadedFiles((prev) => [
        ...prev,
        { filename: result.file.metadata.filename, file_type: result.file.metadata.file_type },
      ]);

      setStatus("Analyzing data...");
      setIsLoading(true);
      const analysis = await analyzeSession(result.session_id);
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: analysis.summary, charts: analysis.chart_paths },
      ]);
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : String(err);
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: `Error: ${message}`, charts: [] },
      ]);
    } finally {
      setIsUploading(false);
      setIsLoading(false);
      setStatus(null);
    }
  }, []);

  const handleAsk = useCallback(
    async (query: string) => {
      if (!sessionId) return;
      setMessages((prev) => [...prev, { role: "user", content: query, charts: [] }]);
      setIsLoading(true);
      setStatus("Thinking...");
      try {
        const result = await askQuestion(sessionId, query);
        setMessages((prev) => [
          ...prev,
          { role: "assistant", content: result.content, charts: result.charts },
        ]);
      } catch (err: unknown) {
        const message = err instanceof Error ? err.message : String(err);
        setMessages((prev) => [
          ...prev,
          { role: "assistant", content: `Error: ${message}`, charts: [] },
        ]);
      } finally {
        setIsLoading(false);
        setStatus(null);
      }
    },
    [sessionId],
  );

  return (
    <div className="flex flex-col h-screen">
      <header className="border-b px-6 py-3 flex items-center justify-between bg-white">
        <h1 className="text-lg font-semibold">AI Data Analyst</h1>
      </header>

      <div className="flex flex-1 overflow-hidden">
        <aside className="w-64 border-r bg-white">
          <FileUploader
            onUpload={handleUpload}
            uploadedFiles={uploadedFiles}
            isUploading={isUploading}
          />
        </aside>

        <main className="flex-1">
          <ChatPanel
            messages={messages}
            sessionId={sessionId}
            onAsk={handleAsk}
            isLoading={isLoading}
          />
        </main>
      </div>

      <StatusBar status={status} isConnected={wsConnected} />
    </div>
  );
}
