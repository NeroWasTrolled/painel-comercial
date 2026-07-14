import { ref } from 'vue'
import { api } from '../api/client'

export function useCatalogOptions() {
  const sellers = ref([])
  const channels = ref([])
  const loading = ref(false)
  const error = ref('')

  async function load() {
    loading.value = true
    error.value = ''
    try {
      const meta = await api.metaOptions()
      sellers.value = meta.sellers || []
      channels.value = meta.channels || []
    } catch (e) {
      error.value = e.message || 'Erro ao carregar opções'
      sellers.value = []
      channels.value = []
    } finally {
      loading.value = false
    }
  }

  return { sellers, channels, loading, error, load }
}
