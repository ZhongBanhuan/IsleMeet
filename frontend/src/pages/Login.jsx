import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { login } from '../api'
import { HeartIcon } from '../components/Icons'

export default function Login() {
  const [id, setId] = useState('')
  const [loading, setLoading] = useState(false)
  const [err, setErr] = useState('')
  const navigate = useNavigate()

  const handleLogin = async () => {
    if (!id.trim()) {
      setErr('请输入你的 id')
      return
    }
    setLoading(true)
    setErr('')
    try {
      const res = await login(id.trim())
      if (res.exists) {
        localStorage.setItem('userId', id.trim())
        localStorage.setItem('gender', res.gender)
        navigate('/')
      } else {
        navigate('/register', { state: { id: id.trim() } })
      }
    } catch (e) {
      setErr('登录失败，请检查后端服务')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-logo">
        <HeartIcon size={64} className="logo-svg" style={{ color: 'var(--color-primary)' }} />
        <h1>心动匹配</h1>
        <p>用一段剧情，找到最懂你的那个人</p>
      </div>
      <div className="field-group">
        <label className="field-label">输入你的专属 id</label>
        <input
          value={id}
          onChange={(e) => setId(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && handleLogin()}
          placeholder="例如：xiaoming"
        />
      </div>
      {err && <p style={{ color: 'var(--color-destructive)', fontSize: 13, marginBottom: 12 }}>{err}</p>}
      <button className="btn btn-primary" onClick={handleLogin} disabled={loading}>
        {loading ? '登录中…' : '登录 / 进入'}
      </button>
      <p style={{ fontSize: 12, color: 'var(--color-muted-foreground)', textAlign: 'center', marginTop: 16 }}>
        新 id 将进入注册流程；已存在 id 直接进入主页
      </p>
    </div>
  )
}
