interface Props {
  score: number;
  isGrounded: boolean;
}

export function GroundednessBar({ score, isGrounded }: Props) {
  const pct = Math.round(score * 100);
  const color = isGrounded ? "#a6e3a1" : "#f38ba8";
  const label = isGrounded ? "Grounded" : "Not Grounded";

  return (
    <div className="flex items-center gap-3 px-4 py-3 bg-[#1e1e2e] border border-[#313244] rounded-lg">
      <span className="text-sm text-[#585b70]">Groundedness:</span>
      <div className="flex-1 bg-[#313244] rounded-full h-2.5 overflow-hidden">
        <div
          className="h-full rounded-full transition-all duration-700"
          style={{ width: `${pct}%`, backgroundColor: color }}
        />
      </div>
      <span className="text-sm font-mono" style={{ color }}>{pct}%</span>
      <span className="text-xs px-2 py-0.5 rounded-full font-medium" style={{ backgroundColor: color + "22", color }}>
        {label}
      </span>
    </div>
  );
}
