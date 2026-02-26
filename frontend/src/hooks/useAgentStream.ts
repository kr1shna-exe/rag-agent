import { useCallback, useRef, useState } from "react";
import type { DoneEvent, StepEvent } from "../types";

const API_BASE = "/api";

export function useAgentStream() {
  const [steps, setSteps] = useState<StepEvent[]>([]);
  const [answer, setAnswer] = useState("");
  const [isStreaming, setIsStreaming] = useState(false);
  const [result, setResult] = useState<DoneEvent | null>(null);
  const [error, setError] = useState<string | null>(null);
  const abortRef = useRef<AbortController | null>(null);

  const reset = useCallback(() => {
    setSteps([]);
    setAnswer("");
    setResult(null);
    setError(null);
  }, []);

  const submit = useCallback(async (query: string, conversationId?: string) => {
    abortRef.current?.abort();
    const controller = new AbortController();
    abortRef.current = controller;

    reset();
    setIsStreaming(true);

    try {
      const res = await fetch(`${API_BASE}/request`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query, conversation_id: conversationId || undefined }),
        signal: controller.signal,
      });

      if (!res.ok) {
        const text = await res.text();
        throw new Error(`HTTP ${res.status}: ${text}`);
      }

      const reader = res.body?.getReader();
      if (!reader) throw new Error("No response body");

      const decoder = new TextDecoder();
      let buffer = "";

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n");
        buffer = lines.pop() || "";

        let currentEvent = "";
        for (const line of lines) {
          if (line.startsWith("event: ")) {
            currentEvent = line.slice(7).trim();
          } else if (line.startsWith("data: ") && currentEvent) {
            const data = line.slice(6);
            try {
              const parsed = JSON.parse(data);
              switch (currentEvent) {
                case "step":
                  setSteps(prev => [...prev, parsed as StepEvent]);
                  break;
                case "answer_chunk":
                  setAnswer(prev => prev + (parsed.chunk || ""));
                  break;
                case "done":
                  setResult(parsed as DoneEvent);
                  break;
                case "error":
                  setError(parsed.message || "Unknown error");
                  break;
              }
            } catch {
              // skip malformed JSON
            }
            currentEvent = "";
          } else if (line === "") {
            currentEvent = "";
          }
        }
      }
    } catch (e: unknown) {
      if (e instanceof DOMException && e.name === "AbortError") return;
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setIsStreaming(false);
    }
  }, [reset]);

  const stop = useCallback(() => {
    abortRef.current?.abort();
    setIsStreaming(false);
  }, []);

  return { steps, answer, isStreaming, result, error, submit, stop, reset };
}
