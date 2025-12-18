import { defineStore } from 'pinia'
import axios from 'axios'

export const useElderStore = defineStore('elder', {
  state: () => ({
    elders: [],
    loading: false
  }),
  actions: {
    async fetchElders() {
      this.loading = true
      try {
        const response = await axios.get('http://localhost:8000/elders')
        this.elders = response.data
        return response.data
      } catch (error) {
        console.error('Failed to fetch elders:', error)
        return []
      } finally {
        this.loading = false
      }
    },
    async createElder(elderData) {
      try {
        const response = await axios.post('http://localhost:8000/elders', elderData)
        this.elders.push(response.data)
        return response.data
      } catch (error) {
        console.error('Failed to create elder:', error)
        throw error
      }
    },
    async updateElder(id, elderData) {
      try {
        const response = await axios.put(`http://localhost:8000/elders/${id}`, elderData)
        const index = this.elders.findIndex(elder => elder.id === id)
        if (index !== -1) {
          this.elders[index] = response.data
        }
        return response.data
      } catch (error) {
        console.error('Failed to update elder:', error)
        throw error
      }
    },
    async deleteElder(id) {
      try {
        await axios.delete(`http://localhost:8000/elders/${id}`)
        this.elders = this.elders.filter(elder => elder.id !== id)
      } catch (error) {
        console.error('Failed to delete elder:', error)
        throw error
      }
    }
  }
})