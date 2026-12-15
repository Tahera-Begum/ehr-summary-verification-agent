import SummaryOutput from "./SummaryOutput";

export default function SummaryPanel({ result }) {
  if (!result) {
    return (
      <section className="panel">
        <div className="panel-header">
          <div>
            <span className="eyebrow">Generated Output</span>
            <h2>AI Clinical Summary</h2>
          </div>
        </div>

        <SummaryOutput summary="" />
      </section>
    );
  }

  return (
    <section className="panel summary-panel">
      <div className="panel-header">
        <div>
          <span className="eyebrow">Generated Output</span>
          <h2>AI Clinical Summary</h2>
        </div>

        <span className="evidence-count">
          {result.summary_retrieved_count ?? 0} evidence chunks
        </span>
      </div>

      <SummaryOutput summary={result.summary} />
    </section>
  );
}