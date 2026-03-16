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
        className={`max-w-[80%] rounded-lg px-4 py-3 ${
          role === "user" ? "bg-blue-600 text-white" : "bg-gray-100 text-gray-900"
        }`}
      >
        <div className="prose prose-sm max-w-none">
          <ReactMarkdown>{content}</ReactMarkdown>
        </div>
        {charts.length > 0 && (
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
