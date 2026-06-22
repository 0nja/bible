import axios from 'axios'

// Relative baseURL — Vite proxies /api to the FastAPI server in dev.
const client = axios.create({ baseURL: '/api', timeout: 30000 })

export async function getHealth() {
  const { data } = await client.get('/health')
  return data
}

export async function getSystem() {
  const { data } = await client.get('/system')
  return data
}

export async function getBooks() {
  const { data } = await client.get('/books')
  return data
}

export async function search(query, top_k = 8) {
  const { data } = await client.post('/search', { query, top_k })
  return data
}

export async function classifyIntent(text) {
  const { data } = await client.post('/intent', { text })
  return data
}

// intent: null = auto-detect, or 'toriteny' | 'fanazavana' | 'fampaherezana'
export async function generate(message, intent = null, top_k = 4) {
  const { data } = await client.post('/generate', { message, intent, top_k })
  return data
}
