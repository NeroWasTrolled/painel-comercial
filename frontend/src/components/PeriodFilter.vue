<template>
  <div class="period-filter">
    <div class="period-summary">
      <span class="period-chip">{{ rangeLabel }}</span>
      <span class="period-hint">Período aplicado nos KPIs e na lista</span>
    </div>
    <div class="presets" role="group" aria-label="Período">
      <button
        v-for="opt in options"
        :key="opt.id"
        type="button"
        :class="{ active: preset === opt.id }"
        :aria-pressed="preset === opt.id"
        @click="selectPreset(opt.id)"
      >
        {{ opt.label }}
      </button>
      <button
        type="button"
        :class="{ active: preset === 'custom' }"
        :aria-pressed="preset === 'custom'"
        @click="preset = 'custom'"
      >
        Personalizado
      </button>
    </div>
    <div v-if="preset === 'custom'" class="custom-range">
      <label>
        De
        <input :value="from" type="date" :max="to" @input="onFrom($event.target.value)" />
      </label>
      <label>
        Até
        <input :value="to" type="date" :min="from" @input="onTo($event.target.value)" />
      </label>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { usePeriod } from '../composables/usePeriod'
import { formatRangeBR } from '../utils/dates'

const emit = defineEmits(['change'])
const { preset, from, to, setPreset, setRange } = usePeriod()

const options = [
  { id: 'today', label: 'Hoje' },
  { id: '7d', label: '7 dias' },
  { id: '30d', label: '30 dias' },
  { id: 'month', label: 'Mês atual' },
]

const rangeLabel = computed(() => formatRangeBR(from.value, to.value))

function selectPreset(id) {
  setPreset(id)
  emit('change')
}

function onFrom(value) {
  setRange(value, to.value)
  emit('change')
}

function onTo(value) {
  setRange(from.value, value)
  emit('change')
}
</script>
