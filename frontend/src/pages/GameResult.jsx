import { useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { MaleIcon, FemaleIcon } from '../components/Icons'

export default function GameResult() {
  const { gameId } = useParams()
  const navigate = useNavigate()
  const [result] = useState(() => {
    const raw = sessionStorage.getItem('lastResult')
    return raw ? JSON.parse(raw) : { game_id: gameId, matches: [], success_count: 0 }
  })

  const allMatches = result.matches || []
  const successCount = result.success_count ?? 0
  const top = allMatches[0]

  return (
    <div className="result-page">
      <div className="result-hero">
        <div className={`result-badge ${successCount > 0 ? 'success' : 'empty'}`}>
          {successCount > 0 ? '匹配成功' : '暂未匹配'}
        </div>
        <h2 className="result-title">
          {successCount > 0 ? `本次匹配成功 ${successCount} 人` : '本次暂无匹配成功的对象'}
        </h2>
        <p className="result-sub">
          {successCount > 0
            ? `最高相似率 ${top.match_percent}% · 相似率 ≥ 66% 算匹配成功`
            : '相似率需达到 66% 才算匹配成功，再试试其他选择吧'}
        </p>
      </div>

      {allMatches.length > 0 && (
        <>
          <div className="result-section-title">
            {successCount > 0 ? '匹配成功的对象' : '所有异性相似率'}
          </div>
          <div className="match-list">
            {(successCount > 0
              ? allMatches.filter((m) => m.match_percent >= 66)
              : allMatches
            ).map((m, idx) => (
              <div className="match-card" key={`${m.user_id}-${idx}`}>
                <div className="match-avatar">{m.gender === 'male' ? <MaleIcon /> : <FemaleIcon />}</div>
                <div className="match-body">
                  <div className="match-name">{m.nickname}</div>
                  <div className="match-meta">
                    {[m.age ? `${m.age}岁` : null, m.height ? `${m.height}cm` : null, m.education]
                      .filter(Boolean)
                      .join(' · ') || '暂无更多信息'}
                  </div>
                </div>
                <div className="match-best">{m.match_percent}%</div>
              </div>
            ))}
          </div>
        </>
      )}

      <div className="result-actions">
        <button className="btn btn-secondary" onClick={() => navigate('/')}>返回广场</button>
        <button className="btn btn-primary" onClick={() => navigate('/matches')}>查看所有匹配</button>
      </div>
    </div>
  )
}
