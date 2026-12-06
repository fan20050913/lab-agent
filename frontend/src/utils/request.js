import axios from 'axios'
import { getToken, removeToken } from './auth'
import router from '@/router'
import { ElMessage } from 'element-plus'

const service = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '',
  timeout: 30000
})

//请求拦截器
service.interceptors.request.use((config) => {
  const token = getToken()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

//返回拦截器
service.interceptors.response.use(
  (res) => {
    const data = res.data
    if (data.code !== 200) {
      ElMessage.error(data.message || '请求失败')
      if (data.code === 401) {
        removeToken()
        router.push('/login')
        return Promise.reject(data)
      }
    }
    return data
  },
  (error) => {
    if (error.response) {
      const httpStatusCode = error.response.status
      if (httpStatusCode === 401) {
        removeToken()
        ElMessage.error('登录过期，请重新登录')
        router.push('/login')
      } else {
        ElMessage.error(error.response.data?.message || '请求失败')
      }
    } else {
      ElMessage.error('网路异常，请检查后端服务')
    }
    return Promise.reject(error)
  }
)

export default service
