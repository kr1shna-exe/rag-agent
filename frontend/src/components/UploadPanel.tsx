import { useState } from "react";

const API_BASE = "/api";

export function UploadPanel() {
  const [text, setText] = useState("");
  const [status, setStatus] = useState<string | null>(null);
  const [uploading, setUploading] = useState(false);

  const handleUpload = async () => {
    if (!text.trim()) return;
    setUploading(true);
    setStatus(null);
    try {
      const res = await fetch(`${API_BASE}/upload`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ documents: [text] }),
      });
      if (res.ok) {
        const data = await res.json();
        setStatus(`Ingested ${data.documents_ingested} doc(s), ${data.chunks_created} chunks created`);
        setText("");
      } else {
        const err = await res.json();
        setStatus(`Error: ${err.detail}`);
      }
    } catch (e) {
      setStatus(`Error: ${e instanceof Error ? e.message : String(e)}`);
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="space-y-3">
      <h3 className="text-sm font-semibold text-[#585b70] uppercase tracking-wider">Upload Document</h3>
      <textarea
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder="Paste document text here..."
        className="w-full h-28 bg-[#1e1e2e] border border-[#313244] rounded-lg p-3 text-sm text-[#cdd6f4] placeholder-[#585b70] resize-none focus:outline-none focus:border-[#89b4fa] transition-colors"
      />
      <button
        onClick={handleUpload}
        disabled={!text.trim() || uploading}
        className="w-full bg-[#313244] text-[#cdd6f4] py-2 rounded-lg text-sm font-medium hover:bg-[#45475a] transition-colors disabled:opacity-40"
      >
        {uploading ? "Uploading..." : "Upload"}
      </button>
      {status && (
        <p className={`text-xs ${status.startsWith("Error") ? "text-[#f38ba8]" : "text-[#a6e3a1]"}`}>
          {status}
        </p>
      )}
    </div>
  );
}
