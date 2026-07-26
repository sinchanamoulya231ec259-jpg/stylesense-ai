const LABELS: Record<string, string> = {
  occasion: "Occasion",
  color: "Color",
  budget: "Budget",
  formality: "Formality",
};

export function ScoreBreakdown({ breakdown }: { breakdown: Record<string, number> }) {
  return (
    <dl className="grid grid-cols-2 gap-x-4 gap-y-1">
      {Object.entries(breakdown).map(([key, value]) => (
        <div key={key} className="flex items-center justify-between gap-2">
          <dt className="text-body-s text-muted-foreground">
            {LABELS[key] ?? key}
          </dt>
          <dd className="font-mono text-body-s text-foreground">
            {Math.round(value * 100)}%
          </dd>
        </div>
      ))}
    </dl>
  );
}
