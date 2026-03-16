"use client";

interface StatusBarProps {
  status: string | null;
  isConnected: boolean;
}

export default function StatusBar({ status, isConnected }: StatusBarProps) {
  return (
    <div className="border-t bg-gray-50 px-4 py-2 text-xs text-gray-500 flex items-center gap-2">
      <span className={`w-2 h-2 rounded-full ${isConnected ? "bg-green-500" : "bg-gray-300"}`} />
      {status || "Ready"}
    </div>
  );
}
