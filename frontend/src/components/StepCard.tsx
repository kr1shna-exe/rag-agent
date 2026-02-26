import { useState } from "react";
import type { StepEvent } from "../types";

const STEP_ICONS: Record<string, string> = {
  intent: "🧭",
  plan: "📋",
  sql_execution: "🗄️",
  vector_search: "🔍",
  synthesis: "✍️",
  evaluation: "✅",
};

interface Props {
  step: StepEvent;
  defaultOpen?: boolean;
}

export function StepCard({ step, defaultOpen = false }: Props) {
  const [open, setOpen] = useState(defaultOpen);
  const icon = STEP_ICONS[step.type] || "⚙️";

  return (
    <div className="border border-[#313244] rounded-lg bg-[#1e1e2e] overflow-hidden">
      <button
        onClick={() => setOpen(!open)}
        className="w-full flex items-center gap-3 px-4 py-3 text-left hover:bg-[#181825] transition-colors"
      >
        <span className="text-lg">{icon}</span>
        <span className="font-medium text-[#cdd6f4] flex-1">{step.title}</span>
        <span className="text-[#585b70] text-sm">{open ? "▲" : "▼"}</span>
      </button>

      {open && (
        <div className="px-4 pb-4 space-y-3">
          {step.thought && (
            <p className="text-[#a6adc8] text-sm italic">{step.thought}</p>
          )}

          {step.type === "intent" && step.result && (
            <div className="flex gap-2">
              <span className="px-2 py-1 rounded text-xs font-mono bg-[#313244] text-[#89b4fa]">
                Route: {String(step.result.intent)}
              </span>
            </div>
          )}

          {step.type === "plan" && Array.isArray(step.result?.steps) && (
            <ol className="list-decimal list-inside text-sm text-[#bac2de] space-y-1">
              {(step.result!.steps as Array<{ tool: string; description: string }>).map((s, i) => (
                <li key={i}>
                  <span className="font-mono text-[#f9e2af]">{s.tool}</span>
                  {" — "}{s.description}
                </li>
              ))}
            </ol>
          )}

          {step.type === "sql_execution" && step.tool_call && (
            <div className="space-y-2">
              <pre className="bg-[#11111b] rounded p-3 text-sm font-mono text-[#a6e3a1] overflow-x-auto">
                {String(step.tool_call.sql)}
              </pre>
              {!!step.tool_call.error && (
                <p className="text-[#f38ba8] text-sm">Error: {String(step.tool_call.error)}</p>
              )}
              {Array.isArray(step.tool_call.results) && step.tool_call.results.length > 0 && (
                <div className="overflow-x-auto">
                  <table className="text-sm w-full">
                    <thead>
                      <tr className="border-b border-[#313244]">
                        {Object.keys((step.tool_call.results as Array<Record<string, unknown>>)[0] || {}).map(col => (
                          <th key={col} className="px-3 py-1 text-left text-[#89b4fa] font-mono text-xs">
                            {col}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {(step.tool_call.results as Array<Record<string, unknown>>).map((row, i) => (
                        <tr key={i} className="border-b border-[#313244]/50">
                          {Object.values(row).map((val, j) => (
                            <td key={j} className="px-3 py-1 text-[#cdd6f4] font-mono text-xs">
                              {String(val)}
                            </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          )}

          {step.type === "vector_search" && step.tool_call && (
            <div className="space-y-2">
              <p className="text-sm text-[#bac2de]">
                <span className="text-[#585b70]">Query:</span> {String(step.tool_call.query)}
              </p>
              <p className="text-sm text-[#bac2de]">
                <span className="text-[#585b70]">Results:</span> {String(step.tool_call.num_results)} chunks found
              </p>
              {!!step.tool_call.top_result && (
                <div className="bg-[#11111b] rounded p-3 text-xs text-[#a6adc8] italic">
                  "{String(step.tool_call.top_result)}"
                </div>
              )}
            </div>
          )}

          {step.type === "evaluation" && step.result && (
            <div className="space-y-2">
              <div className="flex items-center gap-3">
                <span className="text-sm text-[#585b70]">Score:</span>
                <div className="flex-1 bg-[#313244] rounded-full h-2 overflow-hidden">
                  <div
                    className="h-full rounded-full transition-all duration-500"
                    style={{
                      width: `${(step.result.score as number) * 100}%`,
                      backgroundColor: (step.result.score as number) >= 0.6 ? "#a6e3a1" : "#f38ba8",
                    }}
                  />
                </div>
                <span className="text-sm font-mono text-[#cdd6f4]">
                  {((step.result.score as number) * 100).toFixed(0)}%
                </span>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
