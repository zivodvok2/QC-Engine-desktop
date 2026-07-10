import axios from 'axios'

// QC engine client → Servallab Render backend (https://servalab.onrender.com)
// In dev and prod: always calls Servallab directly (absolute URL, bypasses Vite proxy)
// Override with VITE_QC_API_URL if needed
const qcBaseURL = import.meta.env.VITE_QC_API_URL ?? 'https://servalab.onrender.com'
const qcApiKey  = import.meta.env.VITE_QC_API_KEY ?? ''

export const qcClient = axios.create({
  baseURL: qcBaseURL,
  timeout: 120_000,
  headers: qcApiKey ? { 'X-API-Key': qcApiKey } : {},
})

// Dashboard/auth client → this project's local backend (api.py)
// In dev: Vite proxies /api → http://localhost:8000 (empty baseURL = relative)
// In prod: set VITE_DASHBOARD_API_URL to the client's deployed backend URL
const dashboardBaseURL = import.meta.env.VITE_DASHBOARD_API_URL ?? ''

export const dashboardClient = axios.create({
  baseURL: dashboardBaseURL,
  timeout: 120_000,
})

// 401 on dashboard calls → log out and re-prompt login
dashboardClient.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      import('../store/appStore').then(({ useAppStore }) => {
        const { logoutUser, openLogin } = useAppStore.getState()
        logoutUser()
        openLogin('inline')
      })
    }
    const detail = err.response?.data?.detail
    const message =
      typeof detail === 'string'
        ? detail
        : typeof detail === 'object' && detail?.error
          ? detail.error
          : err.message
    return Promise.reject(Object.assign(new Error(message), { status: err.response?.status }))
  },
)

// `client` alias → qcClient (used by upload, qc, eda, interviewers, compare, ai)
export const client = qcClient
