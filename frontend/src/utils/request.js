/** Axios 封装：统一请求/响应 */
import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '@/router'

const service = axios.create({
  baseURL: '/api',
  timeout: 30000
})

service.interceptors.request.use(cfg => {
  const token = localStorage.getItem('token')
  if (token) cfg.headers.Authorization = `Bearer ${token}`
  // 过滤掉值为 null / undefined / 空字符串 的查询参数，避免后端类型校验报错（如 int 字段收到 ""）
  if (cfg.params && typeof cfg.params === 'object') {
    cfg.params = Object.fromEntries(
      Object.entries(cfg.params).filter(([, v]) => v !== null && v !== undefined && v !== '')
    )
  }
  return cfg
})

service.interceptors.response.use(
  res => {
    const data = res.data
    if (data && typeof data === 'object' && 'code' in data) {
      if (data.code === 200) return data
      ElMessage.error(data.msg || '操作失败')
      return Promise.reject(data)
    }
    return res
  },
  err => {
    if (err.response && err.response.status === 401) {
      ElMessage.error('登录已失效，请重新登录')
      localStorage.clear()
      router.push('/login')
    } else {
      ElMessage.error(err.message || '网络错误')
    }
    return Promise.reject(err)
  }
)

export default service
