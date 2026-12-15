import ClaimCard from "./ClaimCard";

export default function VerificationPanel({ result }) {
  if (!result) {
    return (
      <section className="panel">
        <div className="panel-header">
          <div>
            <span className="eyebrow">Trust Layer</span>
            <h2>Claim Verification</h2>
          </div>
        </div>
        <p className="muted-text">
          Verification results will appear after summary generation.
        </p>
      </section>
    );
  }

  const verification = result.verification || {};
  const statusCounts = verification.status_counts || {};
  const results = verification.results || [];

  return (
    <section className="panel verification-panel">
      <div className="panel-header">
        <div>
          <span className="eyebrow">Trust Layer</span>
          <h2>Claim Verification</h2>
        </div>

        <span className="evidence-count">
          {result.extracted_claim_count ?? results.length} claims
        </span>
      </div>

      <div className="status-grid">
        <div className="status-card supported">
          <span>Supported</span>
          <strong>{statusCounts.supported || 0}</strong>
        </div>
        <div className="status-card partial">
          <span>Partial</span>
          <strong>{statusCounts.partially_supported || 0}</strong>
        </div>
        <div className="status-card unsupported">
          <span>Unsupported</span>
          <strong>{statusCounts.unsupported || 0}</strong>
        </div>
        <div className="status-card contradicted">
          <span>Contradicted</span>
          <strong>{statusCounts.contradicted || 0}</strong>
        </div>
      </div>

      <div className="claim-list">
        {results.length > 0 ? (
          results.map((item, index) => (
            <ClaimCard key={`${item.claim}-${index}`} result={item} />
          ))
        ) : (
          <p className="muted-text">No claim results returned.</p>
        )}
      </div>
    </section>
  );
}