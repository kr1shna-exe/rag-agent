import { useCallback, useState } from "react";
import "./index.css";

import { QueryInput } from "./components/QueryInput";
import { ResponseArea } from "./components/ResponseArea";
import { Sidebar } from "./components/Sidebar";
import { UploadPanel } from "./components/UploadPanel";
import { useAgentStream } from "./hooks/useAgentStream";
import { useConversations } from "./hooks/useConversations";
import type { DoneEvent, StepEvent } from "./types";

export function App() {
  const { steps, answer, isStreaming, result, error, submit, reset } = useAgentStream();
  const { conversations, loading, refresh, fetchDetail } = useConversations();

  const [conversationId, setConversationId] = useState<string | null>(null);
  const [showUpload, setShowUpload] = useState(false);

  const [restoredSteps, setRestoredSteps] = useState<StepEvent[]>([]);
  const [restoredAnswer, setRestoredAnswer] = useState("");
  const [restoredResult, setRestoredResult] = useState<DoneEvent | null>(null);
  const [isRestored, setIsRestored] = useState(false);

  const displaySteps = isRestored ? restoredSteps : steps;
  const displayAnswer = isRestored ? restoredAnswer : answer;
  const displayResult = isRestored ? restoredResult : result;

  const handleSubmit = useCallback((query: string) => {
    setIsRestored(false);
    submit(query, conversationId || undefined);
  }, [submit, conversationId]);

  // refresh conversation list when streaming finishes
  if (result && !isStreaming) {
    if (result.conversation_id && result.conversation_id !== conversationId) {
      setConversationId(result.conversation_id);
      refresh();
    }
  }

  const handleNewChat = useCallback(() => {
    setConversationId(null);
    setIsRestored(false);
    reset();
  }, [reset]);

  const handleSelectConversation = useCallback(async (id: string) => {
    const detail = await fetchDetail(id);
    if (!detail) return;

    setConversationId(id);
    reset();

    const assistantMsg = detail.messages.find(m => m.role === "assistant");
    if (assistantMsg) {
      setRestoredSteps(assistantMsg.steps || []);
      setRestoredAnswer(assistantMsg.answer || "");
      setRestoredResult({
        groundedness_score: assistantMsg.groundedness_score || 0,
        is_grounded: assistantMsg.is_grounded || false,
        route: assistantMsg.route || "unknown",
        conversation_id: id,
      });
      setIsRestored(true);
    }
  }, [fetchDetail, reset]);

  return (
    <div className="h-screen flex bg-[#181825] text-[#cdd6f4]">
      <Sidebar
        conversations={conversations}
        activeId={conversationId}
        onSelect={handleSelectConversation}
        onNewChat={handleNewChat}
        loading={loading}
      />

      <div className="flex-1 flex flex-col h-full">
        <header className="flex items-center justify-between px-6 py-4 border-b border-[#313244]">
          <div>
            <h1 className="text-xl font-bold text-[#cdd6f4]">Enterprise Hybrid Data Agent</h1>
            <p className="text-xs text-[#585b70]">SQL + Vector Search + Evaluation Pipeline</p>
          </div>
          <button
            onClick={() => setShowUpload(!showUpload)}
            className="text-sm px-4 py-2 rounded-lg bg-[#313244] text-[#cdd6f4] hover:bg-[#45475a] transition-colors"
          >
            {showUpload ? "Hide Upload" : "Upload Docs"}
          </button>
        </header>

        {showUpload && (
          <div className="px-6 py-4 border-b border-[#313244]">
            <UploadPanel />
          </div>
        )}

        <div className="flex-1 flex flex-col overflow-hidden px-6 py-4 gap-4">
          <ResponseArea
            steps={displaySteps}
            answer={displayAnswer}
            isStreaming={isStreaming}
            result={displayResult}
            error={error}
          />
          <QueryInput onSubmit={handleSubmit} disabled={isStreaming} />
        </div>
      </div>
    </div>
  );
}

export default App;
