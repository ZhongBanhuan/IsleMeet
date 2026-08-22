import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000,
})

// ---------- 认证 ----------
export const login = (id) => api.post('/auth/login', { id }).then((r) => r.data)

// ---------- 用户 ----------
export const createUser = (data) => api.post('/users', data).then((r) => r.data)
export const getUser = (id) => api.get(`/users/${id}`).then((r) => r.data)
export const updateUser = (id, data) => api.put(`/users/${id}`, data).then((r) => r.data)

// ---------- 游戏 ----------
export const listGames = () => api.get('/games').then((r) => r.data)
export const getGame = (gameId, gender) =>
  api.get(`/games/${gameId}`, { params: { gender } }).then((r) => r.data)
export const submitAnswers = (gameId, data) =>
  api.post(`/games/${gameId}/answers`, data).then((r) => r.data)

// ---------- 匹配 ----------
export const getMatches = (userId) => api.get(`/matches/${userId}`).then((r) => r.data)

export default api
