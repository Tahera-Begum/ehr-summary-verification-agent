import { useState } from "react";
import {
  summarizeAndVerifyAdmission,
  summarizeAndVerifyPatient,
} from "../../api/summaryApi";

export default function SummaryControls({
  selectedPatient,
  selectedAdmission,
  onResult,
}) {
  const [query, setQuery] = useState(
    "Summarize what happened during this hospital admission, including major problems, treatments, key labs, imaging, and discharge information."
  );
  const [scope, setScope] = useState("admission");
  const [includeEvidence, setIncludeEvidence] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const canRun =
    selectedPatient &&
    (scope === "patient" || (scope === "admission" && selectedAdmission));

  async function handleGenerate() {
    if (!canRun) {
      setError("Select a patient and admission first.");
      return;
    }

    try {
      setLoading(true);
      setError("");

      const payload = {
        query,
        summary_top_k: 8,
        summary_candidate_limit: 300,
        verification_top_k: 3,
        verification_candidate_limit: 300,
        include_evidence: includeEvidence,
        evidence_text_max_chars: 30000,
      };

      const result =
        scope === "admission"
          ? await summarizeAndVerifyAdmission(
              selectedPatient.subject_id,
              selectedAdmission.hadm_id,
              payload
            )
          : await summarizeAndVerifyPatient(selectedPatient.subject_id, payload);

      onResult(result);
    } catch (err) {
      console.error(err);
      setError(
        err?.response?.data?.detail ||
          "Failed to generate summary. Check backend/LLM connection."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="panel ai-panel">
      <div className="panel-header">
        <div>
          <span className="eyebrow">AI Clinical Review</span>
          <h2>Summary + Verification</h2>
        </div>
      </div>

      <div className="query-box">
        <label>
          Clinical Query
          <textarea
            value={query}
            rows={4}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Ask the agent to summarize, review, or verify the patient record..."
          />
        </label>

        <div className="control-row">
          <label>
            Scope
            <select value={scope} onChange={(e) => setScope(e.target.value)}>
              <option value="admission">Selected Admission</option>
              <option value="patient">Full Patient Record</option>
            </select>
          </label>

          <label className="checkbox-control">
            <input
              type="checkbox"
              checked={includeEvidence}
              onChange={(e) => setIncludeEvidence(e.target.checked)}
            />
            Include evidence text
          </label>
        </div>

        {selectedPatient && (
          <div className="context-banner">
            <span>Patient</span>
            <strong>{selectedPatient.subject_id}</strong>
            {scope === "admission" && selectedAdmission && (
              <>
                <span>Admission</span>
                <strong>{selectedAdmission.hadm_id}</strong>
              </>
            )}
          </div>
        )}

        {error && <div className="error-box">{error}</div>}

        <button
          className="primary-button"
          onClick={handleGenerate}
          disabled={!canRun || loading}
        >
          {loading ? "Generating summary..." : "Generate Summary + Verify"}
        </button>
      </div>
    </section>
  );
}