"use client";

import { useState, useEffect, useCallback, useRef } from "react";
import ChatPanel from "@/components/ChatPanel";
import { uploadFile, analyzeSession, askQuestion, createSession } from "@/lib/api";
import { connectWebSocket } from "@/lib/ws";
import type { ChatMessage } from "@/lib/types";
import Link from "next/link";

const ACCEPTED_EXTENSIONS = ".csv,.xlsx,.xls,.pptx,.pdf";

const TYPE_LABELS: Record<string, string> = {
  csv: "CSV",
  excel: "Excel",
  pptx: "PPT",
  pdf: "PDF",
};

const SUGGESTION_CARDS = [
  {
    icon: (
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
        <polyline points="22 12 18 12 15 21 9 3 6 12 2 12" />
      </svg>
    ),
    category: "Performance",
    text: "Build a report summarizing key metrics, trends, and actionable insights",
  },
  {
    icon: (
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
        <path d="M12 20V10" /><path d="M18 20V4" /><path d="M6 20v-4" />
      </svg>
    ),
    category: "Analysis",
    text: "What are the key statistics and patterns in this dataset?",
  },
  {
    icon: (
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
        <circle cx="12" cy="12" r="10" /><polyline points="12 6 12 12 16 14" />
      </svg>
    ),
    category: "Operations",
    text: "Create visualizations tracking data patterns and distributions",
  },
];

/* ── Typewriter heading ── */
function AnimatedHeading() {
  const phrases = [
    "How can I help you today?",
    "Ready to analyze your data.",
    "Ask me anything.",
    "What insights are you looking for?",
  ];
  const [phraseIndex, setPhraseIndex] = useState(0);
  const [displayed, setDisplayed] = useState("");
  const [isDeleting, setIsDeleting] = useState(false);

  useEffect(() => {
    const current = phrases[phraseIndex];
    let timeout: ReturnType<typeof setTimeout>;

    if (!isDeleting && displayed.length < current.length) {
      // Typing
      timeout = setTimeout(() => {
        setDisplayed(current.slice(0, displayed.length + 1));
      }, 45 + Math.random() * 35);
    } else if (!isDeleting && displayed.length === current.length) {
      // Pause at end
      timeout = setTimeout(() => setIsDeleting(true), 2200);
    } else if (isDeleting && displayed.length > 0) {
      // Deleting
      timeout = setTimeout(() => {
        setDisplayed(current.slice(0, displayed.length - 1));
      }, 25);
    } else if (isDeleting && displayed.length === 0) {
      // Move to next phrase
      setIsDeleting(false);
      setPhraseIndex((prev) => (prev + 1) % phrases.length);
    }

    return () => clearTimeout(timeout);
  }, [displayed, isDeleting, phraseIndex, phrases]);

  return (
    <h1 className="text-4xl font-semibold text-gray-800 mb-10 font-[family-name:var(--font-heading)] min-h-[48px]">
      {displayed}
      <span className="inline-block w-[3px] h-[36px] bg-emerald-500 ml-1 align-middle animate-pulse" />
    </h1>
  );
}

export default function AppPage() {
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [uploadedFiles, setUploadedFiles] = useState<{ filename: string; file_type: string }[]>([]);
  const [isUploading, setIsUploading] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [status, setStatus] = useState<string | null>(null);
  const [wsConnected, setWsConnected] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [sidebarWidth, setSidebarWidth] = useState(220);
  const [isDragging, setIsDragging] = useState(false);
  const [input, setInput] = useState("");
  const fileInputRef = useRef<HTMLInputElement>(null);
  const dragRef = useRef<{ startX: number; startWidth: number } | null>(null);

  useEffect(() => {
    if (!sessionId) return;
    const ws = connectWebSocket(sessionId, (msg) => setStatus(msg));
    ws.onopen = () => setWsConnected(true);
    ws.onclose = () => setWsConnected(false);
    return () => ws.close();
  }, [sessionId]);

  // Sidebar drag-to-resize
  const handleDragStart = useCallback((e: React.MouseEvent) => {
    e.preventDefault();
    dragRef.current = { startX: e.clientX, startWidth: sidebarWidth };
    setIsDragging(true);
  }, [sidebarWidth]);

  useEffect(() => {
    if (!isDragging) return;
    const handleMouseMove = (e: MouseEvent) => {
      if (!dragRef.current) return;
      const delta = e.clientX - dragRef.current.startX;
      const newWidth = Math.max(160, Math.min(400, dragRef.current.startWidth + delta));
      setSidebarWidth(newWidth);
      if (!sidebarOpen && newWidth > 100) setSidebarOpen(true);
    };
    const handleMouseUp = () => {
      setIsDragging(false);
      dragRef.current = null;
      if (sidebarWidth < 100) {
        setSidebarOpen(false);
        setSidebarWidth(60);
      }
    };
    document.addEventListener("mousemove", handleMouseMove);
    document.addEventListener("mouseup", handleMouseUp);
    return () => {
      document.removeEventListener("mousemove", handleMouseMove);
      document.removeEventListener("mouseup", handleMouseUp);
    };
  }, [isDragging, sidebarOpen, sidebarWidth]);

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
        { role: "assistant", content: analysis.summary, charts: analysis.chart_paths || [] },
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

  const handleFileChange = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const file = e.target.files?.[0];
      if (file) handleUpload(file);
      e.target.value = "";
    },
    [handleUpload],
  );

  const handleAsk = useCallback(
    async (query: string) => {
      setMessages((prev) => [...prev, { role: "user", content: query, charts: [] }]);
      setIsLoading(true);
      setStatus("Thinking...");
      setInput("");
      try {
        // Auto-create session if none exists
        let sid = sessionId;
        if (!sid) {
          const session = await createSession();
          sid = session.session_id;
          setSessionId(sid);
        }
        const result = await askQuestion(sid, query);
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

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;
    handleAsk(input.trim());
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      if (!input.trim() || isLoading) return;
      handleAsk(input.trim());
    }
  };

  const handleNewChat = () => {
    setSessionId(null);
    setMessages([]);
    setUploadedFiles([]);
    setStatus(null);
    setInput("");
  };

  const handleSuggestionClick = (text: string) => {
    handleAsk(text);
  };

  const hasMessages = messages.length > 0;

  return (
    <div className="flex h-screen bg-[#fafafa] font-[family-name:var(--font-body)]">
      {/* Hidden file input */}
      <input
        ref={fileInputRef}
        type="file"
        accept={ACCEPTED_EXTENSIONS}
        className="hidden"
        onChange={handleFileChange}
      />

      {/* ── Sidebar ── */}
      <aside
        className={`relative flex flex-col bg-[#0f1e14] text-white flex-shrink-0 ${
          isDragging ? "" : "transition-all duration-300"
        }`}
        style={{ width: sidebarOpen ? sidebarWidth : 60 }}
      >
        {/* Logo + collapse */}
        <div className="flex items-center justify-between px-4 py-4">
          {sidebarOpen && (
            <Link href="/" className="flex items-center gap-2">
              <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-emerald-400 to-green-600 flex items-center justify-center flex-shrink-0">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z" />
                  <polyline points="7.5 4.21 12 6.81 16.5 4.21" />
                  <line x1="12" y1="22.08" x2="12" y2="6.81" />
                </svg>
              </div>
            </Link>
          )}
          <button
            onClick={() => {
              if (sidebarOpen) {
                setSidebarOpen(false);
              } else {
                setSidebarOpen(true);
                setSidebarWidth(220);
              }
            }}
            className="p-1.5 rounded-md hover:bg-white/10 transition-colors text-gray-400 hover:text-white"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              {sidebarOpen ? (
                <><rect x="3" y="3" width="18" height="18" rx="2" /><line x1="9" y1="3" x2="9" y2="21" /><path d="m14 9-3 3 3 3" /></>
              ) : (
                <><rect x="3" y="3" width="18" height="18" rx="2" /><line x1="9" y1="3" x2="9" y2="21" /><path d="m14 15 3-3-3-3" /></>
              )}
            </svg>
          </button>
        </div>

        {/* New Chat button */}
        <div className="px-3 mb-4">
          <button
            onClick={handleNewChat}
            className={`w-full flex items-center gap-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded-lg py-2.5 transition-colors text-sm font-medium ${
              sidebarOpen ? "px-3 justify-start" : "px-0 justify-center"
            }`}
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M12 20h9" /><path d="M16.376 3.622a1 1 0 0 1 3.002 3.002L7.368 18.635a2 2 0 0 1-.855.506l-2.872.838a.5.5 0 0 1-.62-.62l.838-2.872a2 2 0 0 1 .506-.855z" />
            </svg>
            {sidebarOpen && <span>New Chat</span>}
          </button>
        </div>

        {/* Uploaded files */}
        {sidebarOpen && (
          <div className="px-3 flex-1 overflow-y-auto">
            <div className="text-[11px] font-semibold text-gray-500 uppercase tracking-wider mb-2 px-1">
              Files
            </div>
            {uploadedFiles.length === 0 ? (
              <p className="text-xs text-gray-600 px-1">No files uploaded</p>
            ) : (
              <div className="space-y-1">
                {uploadedFiles.map((f, i) => (
                  <div key={i} className="flex items-center gap-2 px-2 py-1.5 rounded-md bg-white/5 text-xs">
                    <span className="text-[10px] font-bold text-emerald-400 bg-emerald-400/10 px-1.5 py-0.5 rounded">
                      {TYPE_LABELS[f.file_type] || f.file_type.toUpperCase()}
                    </span>
                    <span className="truncate text-gray-300">{f.filename}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Bottom: status */}
        <div className="px-3 py-3 border-t border-white/10">
          <div className={`flex items-center gap-2 ${sidebarOpen ? "" : "justify-center"}`}>
            <span
              className={`w-2 h-2 rounded-full flex-shrink-0 ${
                wsConnected ? "bg-emerald-400 shadow-[0_0_6px_rgba(52,211,153,0.5)]" : "bg-gray-600"
              }`}
            />
            {sidebarOpen && (
              <span className="text-xs text-gray-500">
                {wsConnected ? "Connected" : "Disconnected"}
              </span>
            )}
          </div>
        </div>

        {/* Drag handle */}
        <div
          onMouseDown={handleDragStart}
          className={`absolute top-0 right-0 w-1.5 h-full cursor-col-resize group z-20 ${
            isDragging ? "bg-emerald-500/30" : "hover:bg-emerald-500/20"
          } transition-colors`}
        >
          <div className={`absolute top-1/2 -translate-y-1/2 right-0 w-1 h-8 rounded-full transition-opacity ${
            isDragging ? "bg-emerald-400 opacity-100" : "bg-emerald-500/40 opacity-0 group-hover:opacity-100"
          }`} />
        </div>
      </aside>

      {/* ── Main Area ── */}
      <main className="flex-1 flex flex-col min-w-0">
        {!hasMessages ? (
          /* ── Welcome State ── */
          <div className="flex-1 flex flex-col items-center justify-center px-6 pb-8">
            <AnimatedHeading />

            {/* Input card */}
            <div className="w-full max-w-[680px] bg-white rounded-2xl border border-gray-200 shadow-sm overflow-hidden relative">
              {/* Status label */}
              <div className="px-5 pt-4 pb-1">
                <span className={`text-sm transition-colors ${status ? "text-emerald-600" : "text-gray-500"}`}>
                  {status || (isUploading ? "Uploading..." : "Sage is waiting for your input")}
                </span>
              </div>

              {/* Textarea */}
              <form onSubmit={handleSubmit}>
                <textarea
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={handleKeyDown}
                  placeholder="Message Sage..."
                  rows={2}
                  className="w-full px-5 py-2 text-[15px] text-gray-800 placeholder-gray-400 bg-transparent resize-none focus:outline-none"
                />

                {/* Toolbar */}
                <div className="flex items-center justify-between px-4 pb-3 pt-1">
                  <div className="flex items-center gap-1">
                    {/* File upload button */}
                    <button
                      type="button"
                      onClick={() => fileInputRef.current?.click()}
                      disabled={isUploading}
                      className="p-2 rounded-lg hover:bg-gray-100 text-gray-500 hover:text-gray-700 transition-all disabled:opacity-40"
                      title="Upload file"
                    >
                      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                        <path d="M12 5v14M5 12h14" />
                      </svg>
                    </button>

                    {/* Attach button */}
                    <button
                      type="button"
                      onClick={() => fileInputRef.current?.click()}
                      disabled={isUploading}
                      className="p-2 rounded-lg hover:bg-gray-100 text-gray-500 hover:text-gray-700 transition-colors disabled:opacity-40"
                      title="Attach file"
                    >
                      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                        <path d="M13.234 20.252 21 12.3" /><path d="m16 6-8.414 8.586a2 2 0 0 0 0 2.828 2 2 0 0 0 2.828 0l8.414-8.586a4 4 0 0 0 0-5.656 4 4 0 0 0-5.656 0l-8.414 8.586a6 6 0 1 0 8.485 8.485L21 13" />
                      </svg>
                    </button>
                  </div>

                  {/* Send button */}
                  <button
                    type="submit"
                    disabled={isLoading || !input.trim()}
                    className="w-9 h-9 rounded-full bg-emerald-500 hover:bg-emerald-600 text-white flex items-center justify-center transition-colors disabled:bg-gray-200 disabled:text-gray-400"
                  >
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
                      <path d="M2.01 21 23 12 2.01 3 2 10l15 2-15 2z" />
                    </svg>
                  </button>
                </div>
              </form>
            </div>

            {/* Suggestion cards */}
            <div className="w-full max-w-[680px] mt-5 grid grid-cols-2 gap-3">
              {/* Upload card */}
              <button
                onClick={() => fileInputRef.current?.click()}
                disabled={isUploading}
                className="text-left p-5 bg-white rounded-xl border border-gray-200 shadow-sm hover:shadow-md hover:border-emerald-200 transition-all group disabled:opacity-60"
              >
                <span className="inline-flex items-center gap-1.5 text-xs font-medium text-emerald-600 bg-emerald-50 px-2.5 py-1 rounded-full mb-3">
                  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><path d="M12 5v14M5 12h14" /></svg>
                  Upload data
                </span>
                <h3 className="text-base font-semibold text-gray-800 mb-1">Connect my data</h3>
                <p className="text-sm text-gray-500 mb-3">Upload CSV, Excel, PowerPoint, or PDF files</p>
                <div className="flex items-center gap-2 text-gray-400">
                  <span className="text-[10px] font-bold bg-gray-100 px-1.5 py-0.5 rounded">CSV</span>
                  <span className="text-[10px] font-bold bg-gray-100 px-1.5 py-0.5 rounded">XLS</span>
                  <span className="text-[10px] font-bold bg-gray-100 px-1.5 py-0.5 rounded">PPT</span>
                  <span className="text-[10px] font-bold bg-gray-100 px-1.5 py-0.5 rounded">PDF</span>
                </div>
              </button>

              {/* Text suggestion cards */}
              {SUGGESTION_CARDS.map((card, i) => (
                <button
                  key={i}
                  onClick={() => handleSuggestionClick(card.text)}
                  className="text-left p-4 bg-white rounded-xl border border-gray-200 shadow-sm hover:shadow-md hover:border-emerald-200 transition-all"
                >
                  <div className="flex items-center gap-2 mb-2">
                    <span className="text-emerald-600">{card.icon}</span>
                    <span className="text-xs font-medium text-gray-500">{card.category}</span>
                    {sessionId && (
                      <span className="ml-auto w-2 h-2 rounded-full bg-emerald-400" />
                    )}
                  </div>
                  <p className="text-sm text-gray-700 leading-relaxed">{card.text}</p>
                </button>
              ))}
            </div>
          </div>
        ) : (
          /* ── Chat State ── */
          <ChatPanel
            messages={messages}
            sessionId={sessionId}
            onAsk={handleAsk}
            isLoading={isLoading}
            status={status}
            onFileUpload={() => fileInputRef.current?.click()}
          />
        )}
      </main>
    </div>
  );
}
