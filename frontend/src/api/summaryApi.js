import apiClient from "./apiClient";

export async function summarizeAndVerifyPatient(subjectId, payload) {
  const response = await apiClient.post(
    `/summary-verify/patients/${subjectId}`,
    payload
  );

  return response.data;
}

export async function summarizeAndVerifyAdmission(subjectId, hadmId, payload) {
  const response = await apiClient.post(
    `/summary-verify/patients/${subjectId}/admissions/${hadmId}`,
    payload
  );

  return response.data;
}
