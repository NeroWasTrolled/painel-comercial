<template>
  <div class="modal-backdrop" @click.self="$emit('close')">
    <div ref="panel" class="modal" role="dialog" aria-modal="true" :aria-label="title">
      <header class="modal-head">
        <h2>{{ title }}</h2>
        <button type="button" class="ghost" @click="$emit('close')">Fechar</button>
      </header>
      <form class="sale-form" @submit.prevent="submit">
        <label>
          Data
          <input id="modal-sold-at" v-model="form.sold_at" type="date" required />
        </label>
        <label>
          Cliente
          <input
            id="modal-client"
            ref="clientInput"
            v-model="form.client_name"
            type="text"
            maxlength="160"
            required
            autocomplete="organization"
          />
        </label>
        <label>
          Valor (R$)
          <input
            id="modal-amount"
            v-model.number="form.amount"
            type="number"
            min="0.01"
            step="0.01"
            required
          />
        </label>
        <label>
          Vendedor
          <input v-model="form.seller" list="modal-sellers" type="text" maxlength="80" required />
          <datalist id="modal-sellers">
            <option v-for="s in sellers" :key="s" :value="s" />
          </datalist>
        </label>
        <label>
          Canal
          <select v-model="form.channel">
            <option v-for="c in channels" :key="c" :value="c">{{ c }}</option>
          </select>
        </label>
        <label class="full">
          Observações
          <textarea v-model="form.notes" rows="3" maxlength="500" />
        </label>
        <p v-if="error" class="error">{{ error }}</p>
        <div class="modal-actions">
          <button type="button" class="ghost" @click="$emit('close')">Cancelar</button>
          <button type="submit" :disabled="loading">
            {{ loading ? 'Salvando…' : 'Salvar' }}
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted, reactive, ref } from 'vue'
import { api } from '../api/client'
import { todayISO } from '../utils/dates'
import { trapFocus } from '../utils/focusTrap'

const props = defineProps({
  sale: { type: Object, default: null },
  sellers: { type: Array, default: () => [] },
  channels: { type: Array, default: () => [] },
})

const emit = defineEmits(['close', 'saved'])

const title = computed(() => (props.sale ? 'Editar venda' : 'Nova venda'))
const loading = ref(false)
const error = ref('')
const clientInput = ref(null)
const panel = ref(null)

const form = reactive({
  sold_at: props.sale?.sold_at || todayISO(),
  client_name: props.sale?.client_name || '',
  amount: props.sale ? Number(props.sale.amount) : null,
  seller: props.sale?.seller || props.sellers[0] || '',
  channel: props.sale?.channel || props.channels[0] || '',
  notes: props.sale?.notes || '',
})

function onKey(e) {
  trapFocus(panel.value, e)
  if (e.key === 'Escape') emit('close')
}

onMounted(() => {
  document.body.style.overflow = 'hidden'
  window.addEventListener('keydown', onKey)
  clientInput.value?.focus()
})
onUnmounted(() => {
  document.body.style.overflow = ''
  window.removeEventListener('keydown', onKey)
})


async function submit() {
  loading.value = true
  error.value = ''
  const payload = {
    sold_at: form.sold_at,
    client_name: form.client_name.trim(),
    amount: form.amount,
    seller: form.seller.trim(),
    channel: form.channel,
    notes: form.notes.trim() || null,
  }
  try {
    if (props.sale) {
      await api.updateSale(props.sale.id, payload)
    } else {
      await api.createSale(payload)
    }
    emit('saved')
  } catch (e) {
    error.value = e.message || 'Erro ao salvar'
  } finally {
    loading.value = false
  }
}
</script>
