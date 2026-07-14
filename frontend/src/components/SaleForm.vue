<template>
  <section class="block form-block">
    <div class="block-head">
      <h2>Registrar venda</h2>
      <p>Atalho rápido da visão geral</p>
    </div>
    <form class="sale-form" @submit.prevent="submit">
      <label class="full">
        Cliente
        <input
          ref="clientInput"
          v-model="form.client_name"
          type="text"
          maxlength="160"
          required
          placeholder="Nome do cliente"
          autocomplete="organization"
        />
      </label>
      <label>
        Valor (R$)
        <input
          v-model.number="form.amount"
          type="number"
          min="0.01"
          step="0.01"
          inputmode="decimal"
          required
          placeholder="0,00"
        />
      </label>
      <label>
        Data
        <input v-model="form.sold_at" type="date" required />
      </label>
      <label>
        Vendedor
        <input
          v-model="form.seller"
          list="seller-options"
          type="text"
          maxlength="80"
          required
          placeholder="Digite ou escolha"
        />
        <datalist id="seller-options">
          <option v-for="s in sellers" :key="s" :value="s" />
        </datalist>
      </label>
      <label>
        Canal
        <select v-model="form.channel" required>
          <option v-if="!channels.length" disabled value="">Carregando…</option>
          <option v-for="c in channels" :key="c" :value="c">{{ c }}</option>
        </select>
      </label>
      <label class="full">
        Observações
        <input v-model="form.notes" type="text" maxlength="500" placeholder="Opcional" />
      </label>
      <button type="submit" class="full-btn" :disabled="loading || !canSubmit">
        {{ loading ? 'Salvando…' : 'Salvar venda' }}
      </button>
    </form>
  </section>
</template>

<script setup>
import { computed, nextTick, reactive, ref, watch } from 'vue'
import { api } from '../api/client'
import { todayISO } from '../utils/dates'
import { useToast } from '../composables/useToast'

const props = defineProps({
  sellers: { type: Array, default: () => [] },
  channels: { type: Array, default: () => [] },
})

const emit = defineEmits(['created'])
const toast = useToast()
const clientInput = ref(null)

const form = reactive({
  sold_at: todayISO(),
  client_name: '',
  amount: null,
  seller: '',
  channel: '',
  notes: '',
})

watch(
  () => [props.sellers, props.channels],
  () => {
    if (!form.seller && props.sellers.length) form.seller = props.sellers[0]
    if (!form.channel && props.channels.length) form.channel = props.channels[0]
  },
  { immediate: true, deep: true },
)

const loading = ref(false)
const canSubmit = computed(
  () =>
    Boolean(form.client_name.trim()) &&
    Boolean(form.seller.trim()) &&
    Boolean(form.channel) &&
    Number(form.amount) > 0,
)

async function submit() {
  loading.value = true
  try {
    await api.createSale({
      sold_at: form.sold_at,
      client_name: form.client_name.trim(),
      amount: form.amount,
      seller: form.seller.trim(),
      channel: form.channel,
      notes: form.notes.trim() || null,
    })
    form.client_name = ''
    form.amount = null
    form.notes = ''
    form.sold_at = todayISO()
    emit('created')
    await nextTick()
    clientInput.value?.focus()
  } catch (e) {
    toast.error(e.message || 'Erro ao salvar')
  } finally {
    loading.value = false
  }
}
</script>
