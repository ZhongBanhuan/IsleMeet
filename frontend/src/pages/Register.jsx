import { useState } from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import { createUser } from '../api'
import { MaleIcon, FemaleIcon, UserIcon } from '../components/Icons'

export default function Register() {
  const location = useLocation()
  const initialId = location.state?.id || ''
  const [id, setId] = useState(initialId)
  const [gender, setGender] = useState('')
  const [nickname, setNickname] = useState('')
  const [height, setHeight] = useState('')
  const [weight, setWeight] = useState('')
  const [age, setAge] = useState('')
  const [education, setEducation] = useState('')
  const [loading, setLoading] = useState(false)
  const [err, setErr] = useState('')
  const navigate = useNavigate()

  const submit = async (skipOptional) => {
    if (!id.trim()) {
      setErr('请输入你的 id')
      return
    }
    if (!gender || !nickname.trim()) {
      setErr('性别和昵称为必填项')
      return
    }
    setLoading(true)
    setErr('')
    try {
      await createUser({
        id: id.trim(),
        gender,
        nickname: nickname.trim(),
        height: height ? parseInt(height) : null,
        weight: weight ? parseInt(weight) : null,
        age: age ? parseInt(age) : null,
        education: education.trim() || null,
      })
      localStorage.setItem('userId', id.trim())
      localStorage.setItem('gender', gender)
      navigate('/')
    } catch (e) {
      const detail = e.response?.data?.detail
      setErr(typeof detail === 'string' ? detail : '注册失败，请重试')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-page" style={{ justifyContent: 'flex-start', paddingTop: 36 }}>
      <div className="auth-logo" style={{ marginBottom: 20 }}>
        <UserIcon size={64} className="logo-svg" style={{ color: 'var(--color-primary)' }} />
        <h1>完善信息</h1>
      </div>

      <div className="field-group">
        <label className="field-label">你的 id</label>
        <input value={id} onChange={(e) => setId(e.target.value)} placeholder="登录用的 id" />
      </div>

      <div className="field-group">
        <label className="field-label">性别（必选）</label>
        <div className="gender-select">
          <div
            className={`gender-option ${gender === 'male' ? 'active' : ''}`}
            onClick={() => setGender('male')}
          >
            <MaleIcon size={32} />
            <span>男生</span>
          </div>
          <div
            className={`gender-option ${gender === 'female' ? 'active' : ''}`}
            onClick={() => setGender('female')}
          >
            <FemaleIcon size={32} />
            <span>女生</span>
          </div>
        </div>
      </div>

      <div className="field-group">
        <label className="field-label">昵称（必填）</label>
        <input
          value={nickname}
          onChange={(e) => setNickname(e.target.value)}
          placeholder="给自己起个昵称"
        />
      </div>

      <div style={{ display: 'flex', gap: 12 }}>
        <div className="field-group" style={{ flex: 1 }}>
          <label className="field-label">身高 cm（选填）</label>
          <input
            type="number"
            inputMode="numeric"
            value={height}
            onChange={(e) => setHeight(e.target.value)}
            placeholder="如 175"
          />
        </div>
        <div className="field-group" style={{ flex: 1 }}>
          <label className="field-label">体重 kg（选填）</label>
          <input
            type="number"
            inputMode="numeric"
            value={weight}
            onChange={(e) => setWeight(e.target.value)}
            placeholder="如 65"
          />
        </div>
      </div>

      <div style={{ display: 'flex', gap: 12 }}>
        <div className="field-group" style={{ flex: 1 }}>
          <label className="field-label">年龄（选填）</label>
          <input
            type="number"
            inputMode="numeric"
            value={age}
            onChange={(e) => setAge(e.target.value)}
            placeholder="如 24"
          />
        </div>
        <div className="field-group" style={{ flex: 1 }}>
          <label className="field-label">学历（选填）</label>
          <input value={education} onChange={(e) => setEducation(e.target.value)} placeholder="如 本科" />
        </div>
      </div>

      {err && <p style={{ color: 'var(--color-destructive)', fontSize: 13, marginBottom: 12 }}>{err}</p>}

      <button className="btn btn-primary" onClick={() => submit(false)} disabled={loading}>
        {loading ? '提交中…' : '提交并进入'}
      </button>
      <button className="btn btn-secondary" style={{ marginTop: 10 }} onClick={() => submit(true)} disabled={loading}>
        跳过选填，直接进入
      </button>
    </div>
  )
}
