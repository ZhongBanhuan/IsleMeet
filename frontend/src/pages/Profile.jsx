import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { getUser, updateUser } from '../api'
import { MaleIcon, FemaleIcon } from '../components/Icons'

export default function Profile() {
  const [user, setUser] = useState(null)
  const [editing, setEditing] = useState(false)
  const [form, setForm] = useState({})
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const navigate = useNavigate()

  useEffect(() => {
    const userId = localStorage.getItem('userId')
    if (!userId) {
      navigate('/login')
      return
    }
    getUser(userId)
      .then((u) => {
        setUser(u)
        setForm({
          nickname: u.nickname || '',
          height: u.height || '',
          weight: u.weight || '',
          age: u.age || '',
          education: u.education || '',
        })
      })
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [navigate])

  const save = async () => {
    setSaving(true)
    try {
      const updated = await updateUser(user.id, {
        nickname: form.nickname || null,
        height: form.height ? parseInt(form.height) : null,
        weight: form.weight ? parseInt(form.weight) : null,
        age: form.age ? parseInt(form.age) : null,
        education: form.education || null,
      })
      setUser(updated)
      setEditing(false)
    } catch (e) {
      alert('保存失败，请重试')
    } finally {
      setSaving(false)
    }
  }

  const logout = () => {
    if (!confirm('确定退出登录吗？')) return
    localStorage.removeItem('userId')
    localStorage.removeItem('gender')
    navigate('/login')
  }

  if (loading) {
    return (
      <div className="profile-page">
        <p className="loading-text">加载中…</p>
      </div>
    )
  }

  if (!user) {
    return (
      <div className="profile-page">
        <p className="loading-text">用户信息获取失败</p>
      </div>
    )
  }

  return (
    <div className="profile-page">
      <div className="profile-header">
        <div className="avatar">
          {user.gender === 'male' ? <MaleIcon size={44} /> : <FemaleIcon size={44} />}
        </div>
        <div className="nickname">{user.nickname}</div>
        <div className="id">id: {user.id}</div>
      </div>

      <div className="info-card">
        {!editing ? (
          <>
            <div className="info-row">
              <span className="label">性别</span>
              <span className="value">{user.gender === 'male' ? '男生' : '女生'}</span>
            </div>
            <div className="info-row">
              <span className="label">身高</span>
              <span className="value">{user.height ? `${user.height} cm` : '未填写'}</span>
            </div>
            <div className="info-row">
              <span className="label">体重</span>
              <span className="value">{user.weight ? `${user.weight} kg` : '未填写'}</span>
            </div>
            <div className="info-row">
              <span className="label">年龄</span>
              <span className="value">{user.age ? `${user.age} 岁` : '未填写'}</span>
            </div>
            <div className="info-row">
              <span className="label">学历</span>
              <span className="value">{user.education || '未填写'}</span>
            </div>
          </>
        ) : (
          <>
            <div className="field-group">
              <label className="field-label">昵称</label>
              <input value={form.nickname} onChange={(e) => setForm({ ...form, nickname: e.target.value })} />
            </div>
            <div className="field-group">
              <label className="field-label">身高 cm</label>
              <input type="number" inputMode="numeric" value={form.height} onChange={(e) => setForm({ ...form, height: e.target.value })} />
            </div>
            <div className="field-group">
              <label className="field-label">体重 kg</label>
              <input type="number" inputMode="numeric" value={form.weight} onChange={(e) => setForm({ ...form, weight: e.target.value })} />
            </div>
            <div className="field-group">
              <label className="field-label">年龄</label>
              <input type="number" inputMode="numeric" value={form.age} onChange={(e) => setForm({ ...form, age: e.target.value })} />
            </div>
            <div className="field-group">
              <label className="field-label">学历</label>
              <input value={form.education} onChange={(e) => setForm({ ...form, education: e.target.value })} />
            </div>
          </>
        )}
      </div>

      {!editing ? (
        <button className="btn btn-primary" onClick={() => setEditing(true)}>
          编辑信息
        </button>
      ) : (
        <div style={{ display: 'flex', gap: 10 }}>
          <button className="btn btn-secondary" onClick={() => setEditing(false)}>
            取消
          </button>
          <button className="btn btn-primary" onClick={save} disabled={saving}>
            {saving ? '保存中…' : '保存'}
          </button>
        </div>
      )}

      <button className="btn-logout" onClick={logout}>
        退出登录
      </button>
    </div>
  )
}
