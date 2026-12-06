import { getToken } from '@/utils/auth'
import request from '@/utils/request'

export function chatApi(data) {
  return request({
    url: '/api/ai/chat',
    method: 'post',
    data,
    timeout: 90000
  })
}

export async function chatStreamApi(data, onEvent) {
  const baseurl = import.meta.env.VITE_API_BASE_URL
  const token = getToken()

  const res = await fetch(`${baseurl}/api/ai/chat/stream`, {
    method: 'post',
    headers: {
      'Content-Type': 'application/json',
      Accept: 'text/event-stream',
      Authorization: token.startsWith('Bearer') ? token : `Bearer ${token}`
    },
    body: JSON.stringify(data)
  })

  if (res.status === 401) {
    const text = await res.text()
    console.log('401 detail:', text)
    throw new Error('登录已过期，请重新登录')
  }
  if (!res.ok || !res.body) {
    throw new Error('流式请求失败')
  }

  const contentType = res.headers.get('content-type') || ''
  if (!contentType.includes('text/event-stream')) {
    throw new Error('流式返回失败')
  }

  const reader = res.body.getReader()
  const decoder = new TextDecoder('utf-8')
  let buffer = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    buffer += decoder.decode(value, { stream: true })
    const chunks = buffer.split('\n\n')
    buffer = chunks.pop() ?? ''

    for (const chunk of chunks) {
      const line = chunk
        .split('\n')
        .map((item) => item.trim())
        .filter((item) => item.startsWith('data:'))[0]

      if (!line) continue
      const payload = line.replace(/^data:/, '').trim()
      if (!payload || payload === '[DONE]') continue

      try {
        onEvent(JSON.parse(payload))
      } catch {
        // 忽略解析失败
      }
    }
  }
}
