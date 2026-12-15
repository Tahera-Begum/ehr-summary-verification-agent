import { formatDateTime, formatNumber } from "../../utils/formatters";

export default function AdmissionList({
  admissions,
  selectedAdmission,
  onSelectAdmission,
  loading,
}) {
  return (
    <section className="panel admissions-table-panel">
      <div className="panel-header">
        <div>
          <span className="eyebrow">Clinical Encounters</span>
          <h2>Admissions</h2>
        </div>

        {!loading && admissions.length > 0 && (
          <span className="encounter-count">
            {formatNumber(admissions.length)} admissions
          </span>
        )}
      </div>

      {loading && <p className="muted-text">Loading admissions...</p>}

      {!loading && admissions.length === 0 && (
        <p className="muted-text">No admissions found for this patient.</p>
      )}

      {!loading && admissions.length > 0 && (
        <div className="admissions-table-wrapper">
          <div className="admissions-table-header">
            <span>Admission</span>
            <span>Events</span>
            <span>First Event</span>
            <span>Last Event</span>
          </div>

          <div className="admissions-table-body">
            {admissions.map((admission, index) => {
              const hadmId = admission.hadm_id || "Unknown";
              const isSelected = selectedAdmission?.hadm_id === admission.hadm_id;

              return (
                <button
                  key={`${hadmId}-${index}`}
                  className={`admission-table-row ${isSelected ? "selected" : ""}`}
                  onClick={() => onSelectAdmission(admission)}
                >
                  <span className="hadm-cell">HADM {hadmId}</span>
                  <span className="event-cell">
                    {formatNumber(admission.n_events || 0)}
                  </span>
                  <span>{formatDateTime(admission.first_event)}</span>
                  <span>{formatDateTime(admission.last_event)}</span>
                </button>
              );
            })}
          </div>
        </div>
      )}
    </section>
  );
}
