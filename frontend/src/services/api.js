const API_ROOT = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/+$/, '');
const API_BASE = `${API_ROOT}/api/v1`;

async function handleResponse(res) {
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const err = await res.json();
      message = err.detail || err.message || message;
    } catch {
      // ignore non-json error
    }
    throw new Error(message);
  }
  return res.json();
}

export const api = {
  async health() {
    const res = await fetch(`${API_ROOT}/health`);
    return handleResponse(res);
  },

  async createSession(payload) {
    const res = await fetch(`${API_BASE}/sessions`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    return handleResponse(res);
  },

  async listSessions(search = '', gender = '') {
    const params = new URLSearchParams();
    if (search) params.set('search', search);
    if (gender) params.set('gender', gender);
    const res = await fetch(`${API_BASE}/sessions?${params.toString()}`);
    return handleResponse(res);
  },

  async getSession(sessionId) {
    const res = await fetch(`${API_BASE}/sessions/${sessionId}`);
    return handleResponse(res);
  },

  async deleteSession(sessionId) {
    const res = await fetch(`${API_BASE}/sessions/${sessionId}`, { method: 'DELETE' });
    return handleResponse(res);
  },

  async uploadImages(sessionId, { frontFile, sideFile, consentGiven, saveProfile }) {
    const formData = new FormData();
    formData.append('consent_given', String(consentGiven));
    formData.append('save_profile', String(saveProfile));
    formData.append('front_image', frontFile);
    formData.append('side_image', sideFile);

    const res = await fetch(`${API_BASE}/sessions/${sessionId}/upload`, {
      method: 'POST',
      body: formData,
    });
    return handleResponse(res);
  },

  async purgeImages(sessionId) {
    const res = await fetch(`${API_BASE}/sessions/${sessionId}/upload/images`, {
      method: 'DELETE',
    });
    return handleResponse(res);
  },

  async analyzeBody(sessionId, allowDemoFallback = false) {
    const res = await fetch(
      `${API_BASE}/sessions/${sessionId}/analyze?allow_demo_fallback=${allowDemoFallback}`,
      { method: 'POST' }
    );
    return handleResponse(res);
  },

  async updateMeasurements(sessionId, updates) {
    const res = await fetch(`${API_BASE}/sessions/${sessionId}/measurements`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ updates }),
    });
    return handleResponse(res);
  },

  async getGarmentCatalog(gender) {
    const res = await fetch(`${API_BASE}/garments/catalog?gender=${gender}`);
    return handleResponse(res);
  },

  async saveGarments(sessionId, garments) {
    const res = await fetch(`${API_BASE}/sessions/${sessionId}/garments`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ garments }),
    });
    return handleResponse(res);
  },

  async previewFabric(sessionId, garmentConfig) {
    const res = await fetch(`${API_BASE}/fabric/estimate/${sessionId}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(garmentConfig),
    });
    return handleResponse(res);
  },

  getPdfUrl(sessionId) {
    return `${API_BASE}/sessions/${sessionId}/report/pdf`;
  },
};
