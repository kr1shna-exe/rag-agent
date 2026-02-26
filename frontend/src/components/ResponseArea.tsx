import type { DoneEvent, StepEvent } from "../types";
import { AnswerStream } from "./AnswerStream";
import { GroundednessBar } from "./GroundednessBar";
import { StepCard } from "./StepCard";

interface Props {
  steps: StepEvent[];
  answer: string;
  isStreaming: boolean;
  result: DoneEvent | null;
  error: string | null;
}

export function ResponseArea({ steps, answer, isStreaming, result, error }: Props) {
  if (!steps.length && !answer && !isStreaming && !error) {
    return (
      <div className="flex-1 flex items-center justify-center text-[#585b70]">
        <div className="text-center space-y-2">
          <p className="text-4xl">🔍</p>
          <p className="text-lg">Ask a question about your enterprise data</p>
          <p className="text-sm">The agent will route to SQL, vector search, or both</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 overflow-y-auto space-y-3 pr-1">
      {steps.map((step, i) => (
        <StepCard key={i} step={step} defaultOpen={step.type === "sql_execution" || step.type === "vector_search"} />
      ))}

      <AnswerStream answer={answer} isStreaming={isStreaming} />

      {result && (
        <GroundednessBar score={result.groundedness_score} isGrounded={result.is_grounded} />
      )}

      {error && (
        <div className="bg-[#f38ba8]/10 border border-[#f38ba8]/30 rounded-lg p-4 text-[#f38ba8] text-sm">
          {error}
        </div>
      )}
    </div>
  );
}
