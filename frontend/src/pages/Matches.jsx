import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { getMatches } from '../api'
import { MaleIcon, FemaleIcon, HeartIcon } from '../components/Icons'

export default function Matches() {
  const [matches, setMatches] = useState([])
  const [loading, setLoading] = useState(true)
  const navigate = useNavigate()

  useEffect(() => {
    const userId = localStorage.getItem('userId')
    if (!userId) {
      navigate('/login')
      return
    }
    getMatches(userId)
      .then((res) => setMatches(res.matches || []))
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [navigate])

  return (
    <div className="page">
      <h2 className="page-title">我的匹配</h2>

      {loading ? (
        <p className="loading-text">加载中…</p>
      ) : matches.length === 0 ? (
        <div className="empty-state">
          <HeartIcon size={56} className="empty-icon" style={{ color: 'var(--color-secondary)' }} />
          <p className="empty-title">还没有匹配成功的对象</p>
          <p className="empty-sub">相似率达到 66% 即匹配成功，去玩游戏看看吧</p>
          <button className="btn btn-primary" onClick={() => navigate('/')}>去玩游戏</button>
        </div>
      ) : (
        <>
          <p className="match-hint">相似率 ≥ 66% 即算匹配成功</p>
          <div className="match-list">
            {matches.map((m, idx) => (
              <div
                className="match-card"
                key={`${m.user_id}-${idx}`}
                onClick={() => alert(`与 ${m.nickname} 的详细互动页面敬请期待`)}
              >
                <div className="match-avatar">{m.gender === 'male' ? <MaleIcon /> : <FemaleIcon />}</div>
                <div className="match-body">
                  <div className="match-name">{m.nickname}</div>
                  <div className="match-meta">
                    {[m.age ? `${m.age}岁` : null, m.height ? `${m.height}cm` : null, m.education]
                      .filter(Boolean)
                      .join(' · ') || '暂无更多信息'}
                  </div>
                  <div className="match-stats-row">
                    <span className="match-stat">
                      <span className="match-stat-num">{m.match_count}</span> 次匹配成功
                    </span>
                    <span className="match-stat-sep">·</span>
                    <span className="match-stat">
                      平均相似度 <span className="match-stat-num">{m.avg_percent}%</span>
                    </span>
                  </div>
                </div>
                <div className="match-best">{m.match_percent}%</div>
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  )
}
