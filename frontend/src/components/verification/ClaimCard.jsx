function getStatusClass(status) {
  if (status === "supported") return "supported";
  if (status === "partially_supported") return "partial";
  if (status === "contradicted") return "contradicted";
  return "unsupported";
}

export default function ClaimCard({ result }) {
  const status = result.status || "unsupported";

  return (
    <article className="claim-card">
      <div className="claim-header">
        <span className={`claim-status ${getStatusClass(status)}`}>
          {status.replace("_", " ")}
        </span>
      </div>

      <p className="claim-text">{result.claim}</p>

      <p className="claim-explanation">
        {result.explanation || "No explanation provided."}
      </p>

      {result.evidence_ids?.length > 0 && (
        <div className="evidence-list">
          <span>Evidence IDs</span>
          {result.evidence_ids.map((id) => (
            <code key={id}>{id}</code>
          ))}
        </div>
      )}

      {result.retrieved_evidence?.length > 0 && (
        <details className="evidence-details">
          <summary>View retrieved evidence</summary>
          {result.retrieved_evidence.map((item) => (
            <div key={item.chunk_id} className="evidence-item">
              <strong>{item.metadata?.event_type || "Evidence"}</strong>
              <p>{item.text}</p>
            </div>
          ))}
        </details>
      )}
    </article>
  );
}