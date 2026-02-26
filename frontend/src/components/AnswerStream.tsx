interface Props {
  answer: string;
  isStreaming: boolean;
}

export function AnswerStream({ answer, isStreaming }: Props) {
  if (!answer && !isStreaming) return null;

  return (
    <div className="bg-[#1e1e2e] border border-[#313244] rounded-lg p-5">
      <h3 className="text-sm font-semibold text-[#89b4fa] mb-3 uppercase tracking-wider">Answer</h3>
      <div className="text-[#cdd6f4] leading-relaxed whitespace-pre-wrap">
        {answer}
        {isStreaming && (
          <span className="inline-block w-2 h-5 bg-[#89b4fa] ml-0.5 animate-pulse" />
        )}
      </div>
    </div>
  );
}
