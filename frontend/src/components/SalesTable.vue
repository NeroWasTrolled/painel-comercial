<template>
  <section class="block sales-block" :class="{ 'is-refreshing': loading && sales.length }">
    <div class="block-head row-head">
      <div>
        <h2>Lista de vendas</h2>
        <p>
          <template v-if="loading && sales.length">Atualizando… · </template>
          {{ total }} registro(s) · página {{ page }} de {{ pages }}
        </p>
      </div>
    </div>
    <div class="table-scroll">
      <table>
        <thead>
          <tr>
            <th>Data</th>
            <th>Cliente</th>
            <th>Valor</th>
            <th>Vendedor</th>
            <th>Canal</th>
            <th>Obs.</th>
            <th class="actions-col">Ações</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="!sales.length">
            <td colspan="7" class="empty">
              <EmptyState
                title="Nenhuma venda encontrada"
                lead="Ajuste os filtros ou registre uma nova venda neste período."
              />
            </td>
          </tr>
          <tr v-for="sale in sales" :key="sale.id">
            <td>{{ formatDateBR(sale.sold_at) }}</td>
            <td class="client-cell">{{ sale.client_name }}</td>
            <td class="amount-cell">{{ formatBRL(sale.amount) }}</td>
            <td>{{ sale.seller }}</td>
            <td><span class="chip">{{ sale.channel }}</span></td>
            <td class="notes-cell" :title="sale.notes || ''">{{ sale.notes || '—' }}</td>
            <td class="actions-cell">
              <button type="button" class="ghost tiny" @click="$emit('edit', sale)">Editar</button>
              <button type="button" class="ghost tiny danger-ghost" @click="$emit('delete', sale)">
                Excluir
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <div v-if="pages > 1" class="pagination">
      <button type="button" class="ghost" :disabled="page <= 1 || loading" @click="$emit('page', page - 1)">
        Anterior
      </button>
      <span class="page-indicator">{{ page }} / {{ pages }}</span>
      <button
        type="button"
        class="ghost"
        :disabled="page >= pages || loading"
        @click="$emit('page', page + 1)"
      >
        Próxima
      </button>
    </div>
  </section>
</template>

<script setup>
import { formatBRL, formatDateBR } from '../utils/dates'
import EmptyState from './EmptyState.vue'

defineProps({
  sales: { type: Array, default: () => [] },
  total: { type: Number, default: 0 },
  page: { type: Number, default: 1 },
  pages: { type: Number, default: 1 },
  loading: { type: Boolean, default: false },
})

defineEmits(['edit', 'delete', 'page'])
</script>
