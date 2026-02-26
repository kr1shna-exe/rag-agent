import { useCallback, useEffect, useState } from "react";
import type { ConversationDetail, ConversationSummary } from "../types";

const API_BASE = "/api";

export function useConversations() {
  const [conversations, setConversations] = useState<ConversationSummary[]>([]);
  const [loading, setLoading] = useState(false);

  const fetchList = useCallback(async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/conversations`);
      if (res.ok) {
        setConversations(await res.json());
      }
    } catch {
      // silently fail
    } finally {
      setLoading(false);
    }
  }, []);

  const fetchDetail = useCallback(async (id: string): Promise<ConversationDetail | null> => {
    try {
      const res = await fetch(`${API_BASE}/conversations/${id}`);
      if (res.ok) return await res.json();
    } catch {
      // silently fail
    }
    return null;
  }, []);

  useEffect(() => {
    fetchList();
  }, [fetchList]);

  return { conversations, loading, refresh: fetchList, fetchDetail };
}
