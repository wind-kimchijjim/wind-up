import { defineStore } from 'pinia'

export const useWineFilterStore = defineStore('wineFilter', {
  state: () => ({
    filters: null
  }),
  actions: {
    setFilters(filters) {
      this.filters = filters
    },
    clearFilters() {
      this.filters = null
    }
  }
})
