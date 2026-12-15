import { useEffect, useState } from "react";
import { fetchPatientOverview, fetchPatients } from "../../api/patientApi";
import { formatDateTime, formatNumber } from "../../utils/formatters";

const PAGE_SIZE = 20;

export default function PatientSearch({ onSelectPatient }) {
  const [patients, setPatients] = useState([]);
  const [searchTerm, setSearchTerm] = useState("");
  const [offset, setOffset] = useState(0);
  const [hasMore, setHasMore] = useState(true);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function loadPatients({ reset = false } = {}) {
    try {
      setLoading(true);
      setError("");

      const nextOffset = reset ? 0 : offset;

      const data = await fetchPatients({
        limit: PAGE_SIZE,
        offset: nextOffset,
      });

      const newPatients = data.patients || [];

      if (reset) {
        setPatients(newPatients);
        setOffset(newPatients.length);
      } else {
        setPatients((prev) => [...prev, ...newPatients]);
        setOffset((prev) => prev + newPatients.length);
      }

      setHasMore(newPatients.length === PAGE_SIZE);
    } catch (err) {
      console.error(err);
      setError("Could not load patients. Check backend connection.");
    } finally {
      setLoading(false);
    }
  }

  async function handleSearch() {
    const trimmed = searchTerm.trim();

    if (!trimmed) {
      await loadPatients({ reset: true });
      return;
    }

    if (!/^\d+$/.test(trimmed)) {
      setError("Enter a numeric subject ID.");
      return;
    }

    try {
      setLoading(true);
      setError("");

      const patient = await fetchPatientOverview(trimmed);

      setPatients([patient]);
      setOffset(1);
      setHasMore(false);
      onSelectPatient(patient);
    } catch (err) {
      console.error(err);
      setPatients([]);
      setHasMore(false);
      setError(`No patient found for subject ID ${trimmed}.`);
    } finally {
      setLoading(false);
    }
  }

  function handleClearSearch() {
    setSearchTerm("");
    setError("");
    loadPatients({ reset: true });
  }

  useEffect(() => {
    loadPatients({ reset: true });
  }, []);

  return (
    <section className="panel sidebar-panel">
      <div className="panel-header">
        <div>
          <span className="eyebrow">Dataset Browser</span>
          <h2>Patients</h2>
        </div>

        <button
          className="ghost-button"
          onClick={() => loadPatients({ reset: true })}
          disabled={loading}
        >
          {loading ? "Loading" : "Refresh"}
        </button>
      </div>

      <div className="patient-search-box">
        <label>
          Search Subject ID
          <div className="search-row">
            <input
              type="text"
              value={searchTerm}
              placeholder="Enter a MIMIC-IV subject ID"
              onChange={(e) => setSearchTerm(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter") {
                  handleSearch();
                }
              }}
            />
            <button
              className="secondary-button"
              onClick={handleSearch}
              disabled={loading}
            >
              Search
            </button>
          </div>
        </label>

        {searchTerm && (
          <button
            className="clear-search-button"
            onClick={handleClearSearch}
            disabled={loading}
          >
            Clear search
          </button>
        )}
      </div>

      <div className="loaded-row">
        <span className="loaded-count">{formatNumber(patients.length)} loaded</span>
      </div>

      {error && <div className="error-box compact">{error}</div>}

      <div className="patient-list">
        {patients.map((patient) => (
          <button
            key={patient.subject_id}
            className="patient-card"
            onClick={() => onSelectPatient(patient)}
          >
            <div className="patient-card-top">
              <div>
                <strong>Subject {patient.subject_id}</strong>
                <span>
                  {patient.gender} · Age {patient.anchor_age ?? "N/A"}
                </span>
              </div>

              <span className="admission-chip">
                {formatNumber(patient.n_admissions)} admits
              </span>
            </div>

            <div className="mini-stats">
              <span>{formatNumber(patient.n_total_events)} events</span>
              <span>{formatNumber(patient.n_notes)} notes</span>
              <span>{formatNumber(patient.n_labs)} labs</span>
              <span>{formatNumber(patient.n_meds)} meds</span>
            </div>

            <div className="date-range">
              <span>{formatDateTime(patient.first_admit)}</span>
              <span>→</span>
              <span>{formatDateTime(patient.last_discharge)}</span>
            </div>
          </button>
        ))}
      </div>

      {!loading && patients.length === 0 && (
        <p className="muted-text">No patients found.</p>
      )}

      {patients.length > 0 && hasMore && (
        <button
          className="load-more-button"
          onClick={() => loadPatients({ reset: false })}
          disabled={loading}
        >
          {loading ? "Loading..." : "Load More Patients"}
        </button>
      )}
    </section>
  );
}