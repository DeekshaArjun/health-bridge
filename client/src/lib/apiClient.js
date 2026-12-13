const DEFAULT_API_BASE_URL = 'http://localhost:5000/api/v1';

export function getApiBaseUrl() {
  const configured =
    typeof import.meta !== 'undefined' && import.meta.env
      ? import.meta.env.VITE_API_BASE_URL
      : undefined;
  return (configured || DEFAULT_API_BASE_URL).replace(/\/+$/, '');
}

function buildQuery(params = {}) {
  const search = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      search.set(key, String(value));
    }
  });
  const qs = search.toString();
  return qs ? `?${qs}` : '';
}

export async function apiRequest(path, options = {}) {
  const { token, headers: customHeaders, ...fetchOptions } = options;
  const normalizedPath = path.startsWith('/') ? path : `/${path}`;
  const url = `${getApiBaseUrl()}${normalizedPath}`;

  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(customHeaders || {}),
  };

  const response = await fetch(url, {
    ...fetchOptions,
    headers,
  });

  const payload = await response.json().catch(() => null);

  if (!response.ok) {
    const message =
      payload?.error?.message || `Request failed with status ${response.status}`;
    const error = new Error(message);
    error.status = response.status;
    error.code = payload?.error?.code || 'REQUEST_FAILED';
    throw error;
  }

  return payload;
}

export function fetchHealthStatus() {
  return apiRequest('/health');
}

export function registerCitizenAccount(payload) {
  return apiRequest('/auth/register', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function fetchCategories() {
  return apiRequest('/categories');
}

export function fetchSchemes(params = {}) {
  return apiRequest(`/schemes${buildQuery(params)}`);
}

export function fetchSchemeById(schemeId) {
  return apiRequest(`/schemes/${encodeURIComponent(schemeId)}`);
}

export function fetchProviders(params = {}) {
  return apiRequest(`/providers${buildQuery(params)}`);
}

export function fetchProviderById(providerId) {
  return apiRequest(`/providers/${encodeURIComponent(providerId)}`);
}

export function fetchMe(token) {
  return apiRequest('/me', { token });
}

export function updateMe(token, updates) {
  return apiRequest('/me', {
    method: 'PATCH',
    token,
    body: JSON.stringify(updates),
  });
}

export function fetchNeeds(token, params = {}) {
  return apiRequest(`/needs${buildQuery(params)}`, { token });
}

export function createNeed(token, payload) {
  return apiRequest('/needs', {
    method: 'POST',
    token,
    body: JSON.stringify(payload),
  });
}

export function fetchNeedById(token, needId) {
  return apiRequest(`/needs/${encodeURIComponent(needId)}`, { token });
}

export function matchSchemes(token, payload) {
  return apiRequest('/schemes/match', {
    method: 'POST',
    token,
    body: JSON.stringify(payload),
  });
}

export function fetchConsents(token, params = {}) {
  return apiRequest(`/consents${buildQuery(params)}`, { token });
}

export function createConsent(token, payload) {
  return apiRequest('/consents', {
    method: 'POST',
    token,
    body: JSON.stringify(payload),
  });
}

export function withdrawConsent(token, consentId) {
  return apiRequest(`/consents/${encodeURIComponent(consentId)}/withdraw`, {
    method: 'POST',
    token,
  });
}

export function fetchReferrals(token, params = {}) {
  return apiRequest(`/referrals${buildQuery(params)}`, { token });
}

export function createReferral(token, payload, idempotencyKey) {
  return apiRequest('/referrals', {
    method: 'POST',
    token,
    headers: {
      'Idempotency-Key': idempotencyKey,
    },
    body: JSON.stringify(payload),
  });
}

export function fetchReferralById(token, referralId) {
  return apiRequest(`/referrals/${encodeURIComponent(referralId)}`, { token });
}

export function acceptReferral(token, referralId, payload = null) {
  return apiRequest(`/referrals/${encodeURIComponent(referralId)}/accept`, {
    method: 'POST',
    token,
    ...(payload ? { body: JSON.stringify(payload) } : {}),
  });
}

export function declineReferral(token, referralId, reason = '') {
  return apiRequest(`/referrals/${encodeURIComponent(referralId)}/decline`, {
    method: 'POST',
    token,
    body: JSON.stringify({ reason }),
  });
}

export function markReferralDelivered(token, referralId) {
  return apiRequest(`/referrals/${encodeURIComponent(referralId)}/mark-delivered`, {
    method: 'POST',
    token,
  });
}

export function confirmReferralReceived(token, referralId) {
  return apiRequest(`/referrals/${encodeURIComponent(referralId)}/confirm-received`, {
    method: 'POST',
    token,
  });
}

export function cancelReferral(token, referralId) {
  return apiRequest(`/referrals/${encodeURIComponent(referralId)}/cancel`, {
    method: 'POST',
    token,
  });
}

// ---------------------------------------------------------------------------
// Phase 8: Admin Operations & Bounded AI Assistant
// ---------------------------------------------------------------------------

export function fetchAdminOverview(token) {
  return apiRequest('/admin/overview', { token });
}

export function fetchAdminSchemes(token, params = {}) {
  return apiRequest(`/admin/schemes${buildQuery(params)}`, { token });
}

export function createAdminScheme(token, payload) {
  return apiRequest('/admin/schemes', {
    method: 'POST',
    token,
    body: JSON.stringify(payload),
  });
}

export function updateAdminScheme(token, schemeId, payload) {
  return apiRequest(`/admin/schemes/${encodeURIComponent(schemeId)}`, {
    method: 'PATCH',
    token,
    body: JSON.stringify(payload),
  });
}

export function fetchAdminProviders(token, params = {}) {
  return apiRequest(`/admin/providers${buildQuery(params)}`, { token });
}

export function createAdminProvider(token, payload) {
  return apiRequest('/admin/providers', {
    method: 'POST',
    token,
    body: JSON.stringify(payload),
  });
}

export function updateAdminProvider(token, providerId, payload) {
  return apiRequest(`/admin/providers/${encodeURIComponent(providerId)}`, {
    method: 'PATCH',
    token,
    body: JSON.stringify(payload),
  });
}

export function fetchAdminReferrals(token, params = {}) {
  return apiRequest(`/admin/referrals${buildQuery(params)}`, { token });
}

export function fetchAdminAuditLogs(token, params = {}) {
  return apiRequest(`/admin/audit-logs${buildQuery(params)}`, { token });
}

export function explainWithAssistant(token, payload) {
  return apiRequest('/assistant/explain', {
    method: 'POST',
    token,
    body: JSON.stringify(payload),
  });
}

export function fetchFeedback(token, params = {}) {
  return apiRequest(`/feedback${buildQuery(params)}`, { token });
}

export function submitFeedback(token, payload) {
  return apiRequest('/feedback', {
    method: 'POST',
    token,
    body: JSON.stringify(payload),
  });
}
