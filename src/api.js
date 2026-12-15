import { API_BASE_URL } from "../config.js";

const TOKEN_KEY = "ace_access_token";
let accessToken = localStorage.getItem(TOKEN_KEY);

export function setAccessToken(token) {
  accessToken = token;
  if (token) localStorage.setItem(TOKEN_KEY, token);
  else localStorage.removeItem(TOKEN_KEY);
}

export function hasAccessToken() {
  return Boolean(accessToken);
}

async function request(path, options = {}) {
  const headers = new Headers(options.headers || {});
  if (accessToken) headers.set("Authorization", `Bearer ${accessToken}`);
  if (options.body && !(options.body instanceof FormData)) headers.set("Content-Type", "application/json");
  let response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, { ...options, headers });
  } catch {
    throw new Error("Impossible de joindre l'API LIGUËËY. Vérifiez que le serveur FastAPI est démarré.");
  }
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    if (response.status === 401) {
      setAccessToken(null);
      window.dispatchEvent(new Event("ace-session-expired"));
    }
    throw new Error(error.detail || error.message || `Erreur API (${response.status}).`);
  }
  if (response.status === 204) return null;
  const contentType = response.headers.get("Content-Type") || "";
  return contentType.includes("application/json") ? response.json() : response.blob();
}

const json = (method, body) => ({ method, body: JSON.stringify(body) });
const query = (params) => {
  const search = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) if (value) search.set(key, value);
  const suffix = search.toString();
  return suffix ? `?${suffix}` : "";
};

export const api = {
  request,
  login: (credentials) => request("/auth/login", json("POST", credentials)),
  signup: (account) => request("/auth/signup", json("POST", account)),
  me: () => request("/auth/me"),
  changePassword: (data) => request("/auth/change-password", json("POST", data)),
  logout: () => request("/auth/logout", { method: "POST" }),
  projects: (filters = {}) => request(`/projects${query(filters)}`),
  project: (id) => request(`/projects/${id}`),
  createProject: (data) => request("/projects", json("POST", data)),
  updateProject: (id, data) => request(`/projects/${id}`, json("PUT", data)),
  submitProject: (id) => request(`/projects/${id}/submit`, { method: "POST" }),
  reviewProject: (id, data) => request(`/projects/${id}/review`, json("PATCH", data)),
  supports: () => request("/support-requests"),
  support: (id) => request(`/support-requests/${id}`),
  createSupport: (data) => request("/support-requests", json("POST", data)),
  reviewSupport: (id, data) => request(`/support-requests/${id}/review`, json("PATCH", data)),
  messages: () => request("/messages"),
  createMessage: (data) => request("/messages", json("POST", data)),
  profile: () => request("/profile"),
  updateProfile: (data) => request("/profile", json("PATCH", data)),
  candidateProfile: () => request("/employment/profile"),
  updateCandidateProfile: (data) => request("/employment/profile", json("PATCH", data)),
  uploadCandidateCv: (file) => upload("/employment/profile/cv", file),
  searchCandidates: (filters = {}) => request(`/employment/candidates${query(filters)}`),
  downloadCandidateCv: (id) => request(`/employment/candidates/${id}/cv`),
  company: () => request("/companies/me"),
  saveCompany: (data) => request("/companies/me", json("PUT", data)),
  users: () => request("/admin/users"),
  recruiters: () => request("/admin/recruiters"),
  reviewRecruiter: (id, approved) => request(`/admin/recruiters/${id}/approval`, json("PATCH", { approved })),
  adminAnalytics: () => request("/admin/analytics"),
  exportAdminAnalytics: () => request("/admin/analytics/export"),
  adminAccounts: () => request("/admin/accounts"),
  locations: () => request("/locations"),
  createAdminAccount: (data) => request("/admin/accounts", json("POST", data)),
  updateAdminAccount: (id, data) => request(`/admin/accounts/${id}`, json("PATCH", data)),
  uploadProjectDocument: (id, file, category) => upload(`/projects/${id}/documents`, file, { category }),
  uploadSupportDocument: (id, file) => upload(`/support-requests/${id}/documents`, file),
  downloadDocument: (id) => request(`/documents/${id}`),
  exportProjects: (ids, format) => request("/exports", json("POST", { project_ids: ids, format })),
};

function upload(path, file, fields = {}) {
  const form = new FormData();
  form.append("file", file);
  for (const [name, value] of Object.entries(fields)) {
    if (value) form.append(name, value);
  }
  return request(path, { method: "POST", body: form });
}
