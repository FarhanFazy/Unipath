// Central place to configure and call the backend API.
// Change API_BASE if your backend runs somewhere other than localhost:5000.
const API_BASE = window.UNIPATH_API_BASE || 'http://localhost:5000/api';

async function apiGet(path) {
  const res = await fetch(`${API_BASE}${path}`);
  if (!res.ok) throw new Error(`GET ${path} failed: ${res.status}`);
  return res.json();
}

async function apiPost(path, body) {
  const res = await fetch(`${API_BASE}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || `POST ${path} failed: ${res.status}`);
  return data;
}

const UniPathAPI = {
  getDistricts: () => apiGet('/districts'),
  getStreams: () => apiGet('/streams'),
  getPrograms: (stream) => apiGet(stream ? `/programs?stream=${encodeURIComponent(stream)}` : '/programs'),
  getProgramDetail: (id) => apiGet(`/programs/${encodeURIComponent(id)}`),
  predictZScore: (payload) => apiPost('/zscore/predict', payload),
  createAptitudeAttempt: (payload) => apiPost('/aptitude/attempts', payload),
  getAptitudeAttempts: (studentId) => apiGet(`/aptitude/attempts/${studentId}`),
  counselorChat: (payload) => apiPost('/counselor/chat', payload),
};
