export default function Header() {
  return (
    <header className="app-header">
      <div className="brand-block">
        <div className="brand-icon">AI</div>
        <div>
          <h1>EHR Summary & Verification Agent</h1>
          <p>Evidence-grounded clinical summarization using MIMIC-IV</p>
        </div>
      </div>

      <div className="header-badge">
        RAG + LLM Clinical Review
      </div>
    </header>
  );
}
