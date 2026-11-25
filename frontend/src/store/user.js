/** Pinia 用户 Store */
import { defineStore } from 'pinia'
import request from '@/utils/request'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: localStorage.getItem('token') || '',
    user: JSON.parse(localStorage.getItem('user') || 'null'),
    menus: [],
    permissions: []
  }),
  actions: {
    async login (form) {
      const res = await request.post('/auth/login', form)
      this.token = res.data.token
      this.user = res.data.user
      localStorage.setItem('token', this.token)
      localStorage.setItem('user', JSON.stringify(this.user))
      return res.data
    },
    async fetchInfo () {
      const res = await request.get('/auth/info')
      this.user = res.data
      localStorage.setItem('user', JSON.stringify(this.user))
      return res.data
    },
    async fetchMenus () {
      const res = await request.get('/auth/menus')
      this.menus = res.data || []
      return this.menus
    },
    logout () {
      this.token = ''; this.user = null; this.menus = []
      localStorage.clear()
    },
    updateAvatar (url) {
      if (this.user) { this.user.avatar = url; localStorage.setItem('user', JSON.stringify(this.user)) }
    }
  }
})
