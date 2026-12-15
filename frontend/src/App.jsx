import { useEffect, useState } from "react";
import Header from "./components/layout/Header";
import PatientSearch from "./components/patient/PatientSearch";
import PatientOverview from "./components/patient/PatientOverview";
import AdmissionList from "./components/patient/AdmissionList";
import SummaryControls from "./components/summary/SummaryControls";
import SummaryPanel from "./components/summary/SummaryPanel";
import VerificationPanel from "./components/verification/VerificationPanel";
import { fetchPatientAdmissions } from "./api/patientApi";
import "./App.css";

export default function App() {
  const [selectedPatient, setSelectedPatient] = useState(null);
  const [admissions, setAdmissions] = useState([]);
  const [selectedAdmission, setSelectedAdmission] = useState(null);
  const [admissionsLoading, setAdmissionsLoading] = useState(false);
  const [admissionsError, setAdmissionsError] = useState("");
  const [summaryVerifyResult, setSummaryVerifyResult] = useState(null);

  useEffect(() => {
    async function loadAdmissions() {
      if (!selectedPatient?.subject_id) {
        setAdmissions([]);
        setSelectedAdmission(null);
        setSummaryVerifyResult(null);
        return;
      }

      try {
        setAdmissionsLoading(true);
        setAdmissionsError("");
        setSelectedAdmission(null);
        setSummaryVerifyResult(null);

        const data = await fetchPatientAdmissions(selectedPatient.subject_id);
        const admissionList = data.admissions || [];

        setAdmissions(admissionList);

        if (admissionList.length > 0) {
          setSelectedAdmission(admissionList[0]);
        }
      } catch (err) {
        console.error(err);
        setAdmissionsError("Failed to load admissions for this patient.");
        setAdmissions([]);
      } finally {
        setAdmissionsLoading(false);
      }
    }

    loadAdmissions();
  }, [selectedPatient]);

  return (
    <div className="app-shell">
      <Header />

      <main className="dashboard">
        <aside className="sidebar">
          <PatientSearch onSelectPatient={setSelectedPatient} />
        </aside>

        <section className="workspace">
          <div className="workspace-top">
            <PatientOverview patient={selectedPatient} />

            {selectedPatient && (
              <AdmissionList
                admissions={admissions}
                selectedAdmission={selectedAdmission}
                onSelectAdmission={(admission) => {
                  setSelectedAdmission(admission);
                  setSummaryVerifyResult(null);
                }}
                loading={admissionsLoading}
              />
            )}
          </div>

          {admissionsError && <div className="error-box">{admissionsError}</div>}

          {!selectedPatient && (
            <section className="empty-state-card">
              <div className="empty-state-icon">🩺</div>
              <h2>Select a patient to begin</h2>
              <p>
                Choose a patient from the left panel to view longitudinal context,
                admissions, and run AI summary verification.
              </p>
            </section>
          )}

          {selectedPatient && (
            <SummaryControls
              selectedPatient={selectedPatient}
              selectedAdmission={selectedAdmission}
              onResult={setSummaryVerifyResult}
            />
          )}

          <div className="analysis-grid">
            <SummaryPanel result={summaryVerifyResult} />
            <VerificationPanel result={summaryVerifyResult} />
          </div>
        </section>
      </main>
    </div>
  );
}