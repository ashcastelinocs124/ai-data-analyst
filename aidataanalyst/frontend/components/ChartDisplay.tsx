"use client";

import { chartUrl } from "@/lib/api";

interface ChartDisplayProps {
  sessionId: string;
  filename: string;
}

export default function ChartDisplay({ sessionId, filename }: ChartDisplayProps) {
  return (
    <div className="rounded-xl overflow-hidden border border-gray-200 bg-white shadow-sm">
      <img
        src={chartUrl(sessionId, filename)}
        alt="Analysis chart"
        className="w-full"
        loading="lazy"
      />
    </div>
  );
}
