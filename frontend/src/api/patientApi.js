import apiClient from "./apiClient";

export async function fetchPatients({
  limit = 20,
  offset = 0,
} = {}) {
  const response = await apiClient.get("/patients", {
    params: {
      limit,
      offset,
    },
  });

  return response.data;
}

export async function fetchPatientOverview(subjectId) {
  const response = await apiClient.get(`/patients/${subjectId}`);
  return response.data;
}

export async function fetchPatientAdmissions(subjectId) {
  const response = await apiClient.get(`/patients/${subjectId}/admissions`);
  return response.data;
}

export async function fetchPatientTimeline(subjectId, { limit = 50 } = {}) {
  const response = await apiClient.get(`/patients/${subjectId}/timeline`, {
    params: { limit },
  });

  return response.data;
}