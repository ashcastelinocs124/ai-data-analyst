"use client";

import ReactMarkdown from "react-markdown";
import ChartDisplay from "./ChartDisplay";

interface MessageBubbleProps {
  role: "user" | "assistant";
  content: string;
  charts: string[];
  sessionId: string;
}

export default function MessageBubble({ role, content, charts, sessionId }: MessageBubbleProps) {
  return (
    <div className={`flex ${role === "user" ? "justify-end" : "justify-start"} mb-4`}>
      <div
        className={`max-w-[85%] rounded-2xl px-4 py-3 ${
          role === "user"
            ? "bg-emerald-50 border border-emerald-100 rounded-tr-sm text-gray-800"
            : "bg-gray-50 border border-gray-100 rounded-tl-sm text-gray-800"
        }`}
      >
        <div className="prose prose-sm max-w-none prose-p:text-gray-700 prose-strong:text-gray-900 prose-headings:text-gray-900 prose-code:text-emerald-700 prose-code:bg-emerald-50 prose-code:px-1 prose-code:rounded prose-pre:bg-gray-900 prose-pre:text-gray-100 prose-pre:border prose-pre:border-gray-200 prose-li:text-gray-700 prose-a:text-emerald-600">
          <ReactMarkdown>{content}</ReactMarkdown>
        </div>
        {charts && charts.length > 0 && (
          <div className="mt-3 space-y-2">
            {charts.map((chart, i) => (
              <ChartDisplay key={i} sessionId={sessionId} filename={chart} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
