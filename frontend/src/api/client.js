const TOKEN_KEY = 'painel_token'
const NAME_KEY = 'painel_name'

const API_BASE = (import.meta.env.VITE_API_URL || '').replace(/\/$/, '')

function apiUrl(path) {
  return `${API_BASE}${path}`
}

export function getToken() {
  return localStorage.getItem(TOKEN_KEY)
}

export function getUserName() {
  return localStorage.getItem(NAME_KEY) || ''
}

export function setSession(token, fullName) {
  localStorage.setItem(TOKEN_KEY, token)
  localStorage.setItem(NAME_KEY, fullName || '')
}

export function clearSession() {
  localStorage.removeItem(TOKEN_KEY)
  localStorage.removeItem(NAME_KEY)
}

export function isAuthenticated() {
  return Boolean(getToken())
}

function qs(params) {
  const search = new URLSearchParams()
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      search.set(key, String(value))
    }
  })
  return search.toString()
}

async function request(path, options = {}) {
  const headers = { ...(options.headers || {}) }
  if (!(options.body instanceof FormData) && options.body !== undefined) {
    headers['Content-Type'] = 'application/json'
  }
  const token = getToken()
  if (token) headers.Authorization = `Bearer ${token}`

  const url = apiUrl(path)
  const res = await fetch(url, { ...options, headers })
  if (res.status === 401) {
    clearSession()
    if (!path.includes('/auth/login')) {
      window.location.assign('/login')
    }
    throw new Error('Não autorizado')
  }
  if (!res.ok) {
    let detail = 'Erro na requisição'
    try {
      const body = await res.json()
      detail = body.detail || detail
    } catch {
    }
    throw new Error(typeof detail === 'string' ? detail : JSON.stringify(detail))
  }
  if (res.status === 204) return null
  const type = res.headers.get('content-type') || ''
  if (type.includes('application/json')) return res.json()
  return res.blob()
}

export const api = {
  login(username, password) {
    return request('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ username, password }),
    })
  },
  me() {
    return request('/api/me')
  },
  metaOptions() {
    return request('/api/meta/options')
  },
  listCatalog(kind) {
    return request(`/api/catalogs/${kind}`)
  },
  createCatalogItem(kind, name) {
    return request(`/api/catalogs/${kind}`, {
      method: 'POST',
      body: JSON.stringify({ name }),
    })
  },
  deactivateCatalogItem(kind, id) {
    return request(`/api/catalogs/${kind}/${id}`, { method: 'DELETE' })
  },
  metrics(from, to) {
    return request(`/api/metrics?${qs({ from, to })}`)
  },
  sales(params) {
    return request(`/api/sales?${qs(params)}`)
  },
  createSale(payload) {
    return request('/api/sales', {
      method: 'POST',
      body: JSON.stringify(payload),
    })
  },
  updateSale(id, payload) {
    return request(`/api/sales/${id}`, {
      method: 'PUT',
      body: JSON.stringify(payload),
    })
  },
  deleteSale(id) {
    return request(`/api/sales/${id}`, { method: 'DELETE' })
  },
  async exportSales(params) {
    const token = getToken()
    const res = await fetch(apiUrl(`/api/sales/export?${qs(params)}`), {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    })
    if (!res.ok) throw new Error('Falha ao exportar CSV')
    return res.blob()
  },
  getGoal() {
    return request('/api/goals')
  },
  updateGoal(payload) {
    return request('/api/goals', {
      method: 'PUT',
      body: JSON.stringify(payload),
    })
  },
}
