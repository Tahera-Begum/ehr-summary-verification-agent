import { formatDateTime, formatNumber } from "../../utils/formatters";

export default function PatientOverview({ patient }) {
  if (!patient) {
    return (
      <section className="panel overview-panel compact-overview">
        <div className="panel-header">
          <div>
            <span className="eyebrow">Patient Context</span>
            <h2>Overview</h2>
          </div>
        </div>
        <p className="muted-text">Select a patient to view details.</p>
      </section>
    );
  }

  return (
    <section className="panel overview-panel compact-overview">
      <div className="overview-header-row">
        <div>
          <span className="eyebrow">Patient Context</span>
          <h2>Subject {patient.subject_id}</h2>
        </div>

        <span className="identity-pill">
          {patient.gender} · Age {patient.anchor_age ?? "N/A"}
        </span>
      </div>

      <div className="metric-grid compact-metric-grid">
        <div className="metric-card">
          <span>Admissions</span>
          <strong>{formatNumber(patient.n_admissions)}</strong>
        </div>

        <div className="metric-card">
          <span>Total Events</span>
          <strong>{formatNumber(patient.n_total_events)}</strong>
        </div>

        <div className="metric-card">
          <span>Notes</span>
          <strong>{formatNumber(patient.n_notes)}</strong>
        </div>

        <div className="metric-card">
          <span>Labs</span>
          <strong>{formatNumber(patient.n_labs)}</strong>
        </div>

        <div className="metric-card">
          <span>Medications</span>
          <strong>{formatNumber(patient.n_meds)}</strong>
        </div>

        <div className="metric-card">
          <span>ICU Stays</span>
          <strong>{formatNumber(patient.n_icu_stays)}</strong>
        </div>
      </div>

      <div className="timeline-strip compact-timeline-strip">
        <div>
          <span>First Admit</span>
          <strong>{formatDateTime(patient.first_admit)}</strong>
        </div>
        <div>
          <span>Last Discharge</span>
          <strong>{formatDateTime(patient.last_discharge)}</strong>
        </div>
      </div>
    </section>
  );
}
