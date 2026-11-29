import axios from 'axios';

const tokenKey = 'ai-powered-crm.session';
export const readToken = () => sessionStorage.getItem(tokenKey);
export function saveToken(token) {
  if (token) sessionStorage.setItem(tokenKey, token);
  else sessionStorage.removeItem(tokenKey);
}

export const api = axios.create({ baseURL: '/api', timeout: 12000 });
api.interceptors.request.use(config => {
  const token = readToken();
  if (token) config.headers.Authorization = 'Bearer ' + token;
  return config;
});
api.interceptors.response.use(response => response, error => {
  if (error.response?.status === 401 && error.config?.url !== '/auth/token') {
    saveToken(null);
    window.dispatchEvent(new Event('crm:expired'));
  }
  return Promise.reject(error);
});

export function errorText(error) {
  const detail = error.response?.data?.detail;
  if (typeof detail === 'string') return detail;
  if (Array.isArray(detail)) {
    return detail.map(entry => {
      const label = String(entry.loc?.at(-1) || 'Input').replaceAll('_', ' ');
      return label.charAt(0).toUpperCase() + label.slice(1) + ' — ' + entry.msg;
    }).join(' ');
  }
  return error.response ? 'The request could not be completed. Try again.' : 'Could not reach the CRM service. Try again.';
}
