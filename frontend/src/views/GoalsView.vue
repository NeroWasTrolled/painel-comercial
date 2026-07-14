<template>
  <div class="page">
    <header class="page-header">
      <div>
        <h1>Metas</h1>
        <p class="page-lead">Defina as metas semanal e mensal usadas no painel.</p>
      </div>
    </header>

    <section class="block goal-panel">
      <form class="goal-grid" @submit.prevent="save">
        <label>
          Meta semanal (R$)
          <input v-model.number="weekly" type="number" min="1" step="0.01" required />
        </label>
        <label>
          Meta mensal (R$)
          <input v-model.number="monthly" type="number" min="1" step="0.01" required />
        </label>
        <div class="goal-actions">
          <button type="submit" :disabled="saving">
            {{ saving ? 'Salvando…' : 'Salvar metas' }}
          </button>
          <p v-if="message" :class="ok ? 'ok-msg' : 'error'">{{ message }}</p>
        </div>
      </form>
      <p v-if="updatedAt" class="meta-updated">Última atualização: {{ updatedAt }}</p>
    </section>

    <section class="block">
      <div class="block-head">
        <h2>Como as metas entram no cálculo</h2>
        <p>Regras objetivas — úteis ao reutilizar este módulo.</p>
      </div>
      <ul class="rules-list">
        <li>
          <strong>Semanal:</strong> soma das vendas de segunda a domingo da semana corrente ÷ meta
          semanal.
        </li>
        <li>
          <strong>Mensal:</strong> soma das vendas do mês civil corrente ÷ meta mensal.
        </li>
        <li>
          Os KPIs do período filtrado (receita, ticket, gráfico) usam o intervalo escolhido no
          filtro — independentes da meta.
        </li>
      </ul>
    </section>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { api } from '../api/client'
import { useToast } from '../composables/useToast'

const toast = useToast()
const weekly = ref(null)
const monthly = ref(null)
const saving = ref(false)
const message = ref('')
const ok = ref(false)
const updatedAt = ref('')

async function load() {
  const g = await api.getGoal()
  weekly.value = Number(g.weekly_amount)
  monthly.value = Number(g.monthly_amount)
  updatedAt.value = g.updated_at
    ? new Date(g.updated_at).toLocaleString('pt-BR')
    : ''
}

async function save() {
  saving.value = true
  message.value = ''
  ok.value = false
  try {
    await api.updateGoal({
      weekly_amount: weekly.value,
      monthly_amount: monthly.value,
    })
    ok.value = true
    message.value = 'Metas atualizadas.'
    toast.success('Metas atualizadas')
    await load()
  } catch (e) {
    message.value = e.message || 'Falha ao salvar'
    toast.error(message.value)
  } finally {
    saving.value = false
  }
}

onMounted(async () => {
  try {
    await load()
  } catch (e) {
    message.value = e.message || 'Erro ao carregar metas'
    toast.error(message.value)
  }
})
</script>
