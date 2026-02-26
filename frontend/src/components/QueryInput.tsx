import { useState, type FormEvent } from "react";

interface Props {
  onSubmit: (query: string) => void;
  disabled?: boolean;
}

export function QueryInput({ onSubmit, disabled }: Props) {
  const [query, setQuery] = useState("");

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    const trimmed = query.trim();
    if (!trimmed || disabled) return;
    onSubmit(trimmed);
    setQuery("");
  };

  return (
    <form onSubmit={handleSubmit} className="flex gap-2">
      <input
        type="text"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder="Ask about your enterprise data..."
        disabled={disabled}
        className="flex-1 bg-[#1e1e2e] border border-[#313244] rounded-lg px-4 py-3 text-[#cdd6f4] placeholder-[#585b70] focus:outline-none focus:border-[#89b4fa] transition-colors disabled:opacity-50"
      />
      <button
        type="submit"
        disabled={disabled || !query.trim()}
        className="bg-[#89b4fa] text-[#1e1e2e] px-6 py-3 rounded-lg font-semibold hover:bg-[#74c7ec] transition-colors disabled:opacity-40 disabled:cursor-not-allowed"
      >
        {disabled ? "Processing..." : "Send"}
      </button>
    </form>
  );
}
