import type { ConversationSummary } from "../types";

interface Props {
  conversations: ConversationSummary[];
  activeId: string | null;
  onSelect: (id: string) => void;
  onNewChat: () => void;
  loading: boolean;
}

function formatTime(iso: string): string {
  try {
    const d = new Date(iso);
    const now = new Date();
    const diffMs = now.getTime() - d.getTime();
    const diffMin = Math.floor(diffMs / 60000);
    if (diffMin < 1) return "just now";
    if (diffMin < 60) return `${diffMin}m ago`;
    const diffHr = Math.floor(diffMin / 60);
    if (diffHr < 24) return `${diffHr}h ago`;
    return d.toLocaleDateString();
  } catch {
    return "";
  }
}

export function Sidebar({ conversations, activeId, onSelect, onNewChat, loading }: Props) {
  return (
    <div className="w-72 bg-[#11111b] border-r border-[#313244] flex flex-col h-full">
      <div className="p-4 border-b border-[#313244]">
        <button
          onClick={onNewChat}
          className="w-full bg-[#89b4fa] text-[#1e1e2e] py-2.5 rounded-lg font-semibold hover:bg-[#74c7ec] transition-colors text-sm"
        >
          + New Chat
        </button>
      </div>

      <div className="flex-1 overflow-y-auto">
        {loading && (
          <p className="text-[#585b70] text-sm text-center py-4">Loading...</p>
        )}

        {!loading && conversations.length === 0 && (
          <p className="text-[#585b70] text-sm text-center py-4">No conversations yet</p>
        )}

        {conversations.map((conv) => (
          <button
            key={conv.id}
            onClick={() => onSelect(conv.id)}
            className={`w-full text-left px-4 py-3 border-b border-[#313244]/50 hover:bg-[#181825] transition-colors ${
              activeId === conv.id ? "bg-[#181825] border-l-2 border-l-[#89b4fa]" : ""
            }`}
          >
            <p className="text-sm text-[#cdd6f4] truncate">{conv.title}</p>
            <p className="text-xs text-[#585b70] mt-0.5">{formatTime(conv.updated_at)}</p>
          </button>
        ))}
      </div>

      <div className="p-3 border-t border-[#313244] text-center">
        <p className="text-xs text-[#585b70]">Enterprise Hybrid Data Agent</p>
      </div>
    </div>
  );
}
