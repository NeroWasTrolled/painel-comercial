export function todayISO() {
  return new Date().toISOString().slice(0, 10)
}

function toISO(d) {
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${day}`
}

export function periodForPreset(preset) {
  const now = new Date()
  const to = toISO(now)
  const start = new Date(now)

  if (preset === 'today') {
    return { from: to, to }
  }
  if (preset === '7d') {
    start.setDate(start.getDate() - 6)
    return { from: toISO(start), to }
  }
  if (preset === '30d') {
    start.setDate(start.getDate() - 29)
    return { from: toISO(start), to }
  }
  if (preset === 'month') {
    const from = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-01`
    return { from, to }
  }
  return { from: to, to }
}

export function formatBRL(value) {
  const n = Number(value) || 0
  return n.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' })
}

export function formatDateBR(iso) {
  if (!iso) return '—'
  const [y, m, d] = iso.split('-')
  return `${d}/${m}/${y}`
}

export function formatRangeBR(from, to) {
  if (!from || !to) return ''
  if (from === to) return formatDateBR(from)
  return `${formatDateBR(from)} – ${formatDateBR(to)}`
}

export function greetingNow(date = new Date()) {
  const h = date.getHours()
  if (h < 12) return 'Bom dia'
  if (h < 18) return 'Boa tarde'
  return 'Boa noite'
}
