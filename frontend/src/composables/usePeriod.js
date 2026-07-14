import { reactive, toRefs, watch } from 'vue'
import { periodForPreset } from '../utils/dates'

const STORAGE_KEY = 'painel_period'

function loadStored() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (!raw) return null
    const data = JSON.parse(raw)
    if (!data?.preset || !data?.from || !data?.to) return null
    return data
  } catch {
    return null
  }
}

const stored = loadStored()
const fallback = periodForPreset('7d')

const state = reactive({
  preset: stored?.preset || '7d',
  from: stored?.from || fallback.from,
  to: stored?.to || fallback.to,
})

watch(
  state,
  (value) => {
    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify({ preset: value.preset, from: value.from, to: value.to }),
    )
  },
  { deep: true },
)

export function usePeriod() {
  function setPreset(id) {
    state.preset = id
    if (id !== 'custom') {
      const range = periodForPreset(id)
      state.from = range.from
      state.to = range.to
    }
  }

  function setRange(from, to) {
    state.preset = 'custom'
    state.from = from
    state.to = to
  }

  return {
    ...toRefs(state),
    setPreset,
    setRange,
  }
}
