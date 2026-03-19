"use client";

import { useState, useRef, useEffect } from "react";
import MessageBubble from "./MessageBubble";
import type { ChatMessage } from "@/lib/types";

interface ChatPanelProps {
  messages: ChatMessage[];
  sessionId: string | null;
  onAsk: (query: string) => void;
  isLoading: boolean;
  status?: string | null;
  onFileUpload?: () => void;
}

export default function ChatPanel({ messages, sessionId, onAsk, isLoading, status, onFileUpload }: ChatPanelProps) {
  const [input, setInput] = useState("");
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;
    onAsk(input.trim());
    setInput("");
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      if (input.trim() && !isLoading) {
        onAsk(input.trim());
        setInput("");
      }
    }
  };

  return (
    <div className="flex flex-col h-full">
      {/* Messages */}
      <div className="flex-1 overflow-y-auto px-6 py-5">
        <div className="max-w-[760px] mx-auto">
          {messages.map((msg, i) => (
            <MessageBubble
              key={i}
              role={msg.role}
              content={msg.content}
              charts={msg.charts}
              sessionId={sessionId || ""}
            />
          ))}
          {isLoading && (
            <div className="flex justify-start mb-4">
              <div className="bg-gray-50 border border-gray-100 rounded-2xl rounded-tl-sm px-4 py-3">
                <div className="flex items-center gap-2">
                  <div className="flex items-center gap-1">
                    <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
                    <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse [animation-delay:0.2s]" />
                    <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse [animation-delay:0.4s]" />
                  </div>
                  {status && (
                    <span className="text-xs text-gray-400 ml-1">{status}</span>
                  )}
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>
      </div>

      {/* Input bar */}
      <div className="border-t border-gray-200 bg-white px-6 py-3">
        <form onSubmit={handleSubmit} className="max-w-[760px] mx-auto">
          <div className="flex items-end gap-2 bg-gray-50 border border-gray-200 rounded-2xl px-3 py-2 focus-within:border-emerald-300 focus-within:ring-1 focus-within:ring-emerald-200 transition-all">
            {/* File upload button */}
            {onFileUpload && (
              <button
                type="button"
                onClick={onFileUpload}
                className="p-1.5 rounded-lg hover:bg-gray-200 text-gray-500 hover:text-gray-700 transition-colors flex-shrink-0 mb-0.5"
                title="Upload file"
              >
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <path d="M12 5v14M5 12h14" />
                </svg>
              </button>
            )}

            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="Message Sage..."
              disabled={isLoading}
              rows={1}
              className="flex-1 bg-transparent text-[15px] text-gray-800 placeholder-gray-400 resize-none focus:outline-none disabled:opacity-40 py-1.5 max-h-32"
              style={{ minHeight: "36px" }}
            />

            {/* Send button */}
            <button
              type="submit"
              disabled={isLoading || !input.trim()}
              className="w-9 h-9 rounded-full bg-emerald-500 hover:bg-emerald-600 text-white flex items-center justify-center transition-colors disabled:bg-gray-200 disabled:text-gray-400 flex-shrink-0 mb-0.5"
            >
              <svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor">
                <path d="M2.01 21 23 12 2.01 3 2 10l15 2-15 2z" />
              </svg>
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
