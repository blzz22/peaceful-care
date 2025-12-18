import { defineStore } from 'pinia'
import axios from 'axios'

export const useCheckStore = defineStore('check', {
  state: () => ({
    checks: [],
    loading: false
  }),
  actions: {
    async fetchChecks(date) {
      this.loading = true
      try {
        const response = await axios.get(`http://localhost:8000/checks?check_date=${date}`)
        this.checks = response.data
        return response.data
      } catch (error) {
        console.error('Failed to fetch checks:', error)
        return []
      } finally {
        this.loading = false
      }
    },
    async createCheck(checkData) {
      try {
        const response = await axios.post('http://localhost:8000/checks', checkData)
        this.checks.push(response.data)
        return response.data
      } catch (error) {
        console.error('Failed to create check:', error)
        throw error
      }
    },
    async updateCheck(id, checkData) {
      try {
        const response = await axios.put(`http://localhost:8000/checks/${id}`, checkData)
        const index = this.checks.findIndex(check => check.id === id)
        if (index !== -1) {
          this.checks[index] = response.data
        }
        return response.data
      } catch (error) {
        console.error('Failed to update check:', error)
        throw error
      }
    },
    async deleteCheck(id) {
      try {
        await axios.delete(`http://localhost:8000/checks/${id}`)
        this.checks = this.checks.filter(check => check.id !== id)
      } catch (error) {
        console.error('Failed to delete check:', error)
        throw error
      }
    },
    async exportChecks(date) {
      try {
        const response = await axios.get(`http://localhost:8000/checks/export?check_date=${date}`, {
          responseType: 'blob'
        })
        const blob = new Blob([response.data], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
        const url = window.URL.createObjectURL(blob)
        const a = document.createElement('a')
        a.href = url
        a.download = `健康检查记录_${date}.xlsx`
        document.body.appendChild(a)
        a.click()
        document.body.removeChild(a)
        window.URL.revokeObjectURL(url)
      } catch (error) {
        console.error('Failed to export checks:', error)
        throw error
      }
    }
  }
})