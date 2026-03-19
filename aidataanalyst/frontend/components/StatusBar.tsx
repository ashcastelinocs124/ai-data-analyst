"use client";

interface StatusBarProps {
  status: string | null;
  isConnected: boolean;
}

export default function StatusBar({ status, isConnected }: StatusBarProps) {
  return (
    <div className="border-t border-emerald-900/30 bg-[#020a04]/90 backdrop-blur-sm px-4 py-2 text-xs text-emerald-600/70 flex items-center gap-2">
      <span className={`w-2 h-2 rounded-full ${isConnected ? "bg-emerald-500 animate-pulse" : "bg-emerald-900/50"}`} />
      {status || "Ready"}
    </div>
  );
}
