const WS_BASE = process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000";

export function connectWebSocket(
  sessionId: string,
  onStatus: (message: string) => void,
): WebSocket {
  const ws = new WebSocket(`${WS_BASE}/ws/${sessionId}`);

  ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    if (data.type === "status") {
      onStatus(data.message);
    }
  };

  ws.onopen = () => {
    ws.send(JSON.stringify({ type: "ping" }));
  };

  return ws;
}
