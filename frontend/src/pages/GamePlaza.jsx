import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { listGames, getGame } from '../api'
import { GamePadIcon } from '../components/Icons'

export default function GamePlaza() {
  const [games, setGames] = useState([])
  const [loading, setLoading] = useState(true)
  const [detail, setDetail] = useState(null)
  const [detailLoading, setDetailLoading] = useState(false)
  const navigate = useNavigate()

  useEffect(() => {
    const userId = localStorage.getItem('userId')
    if (!userId) {
      navigate('/login')
      return
    }
    listGames()
      .then(setGames)
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [navigate])

  const viewDetail = async (gameId) => {
    setDetailLoading(true)
    setDetail({ id: gameId, name: '', description: '', cover: '', nodes: {} })
    try {
      const g = await getGame(gameId)
      setDetail(g)
    } catch (e) {
      setDetail(null)
    } finally {
      setDetailLoading(false)
    }
  }

  const enterGame = (gameId) => {
    navigate(`/games/${gameId}`)
  }

  if (loading) {
    return (
      <div className="page">
        <p className="loading-text">加载中…</p>
      </div>
    )
  }

  return (
    <div className="page">
      <h2 className="page-title">游戏广场</h2>
      <div className="game-list">
        {games.map((g) => (
          <div className="game-card" key={g.id}>
            <div className="cover">{g.cover}</div>
            <div className="info">
              <div className="name">{g.name}</div>
              <div className="desc">{g.description}</div>
              <div className="actions">
                <button className="btn btn-secondary" onClick={() => viewDetail(g.id)}>
                  查看详情
                </button>
                <button className="btn btn-primary" onClick={() => enterGame(g.id)}>
                  进入游戏
                </button>
              </div>
            </div>
          </div>
        ))}
        {games.length === 0 && (
          <div className="empty-state">
            <GamePadIcon size={56} className="empty-icon" style={{ color: 'var(--color-muted-foreground)' }} />
            <p className="empty-title">还没有游戏</p>
            <p className="empty-sub">请在后端 games 文件夹添加 JSON</p>
          </div>
        )}
      </div>

      {/* 详情弹窗 */}
      {detail && (
        <div className="modal-mask" onClick={() => setDetail(null)}>
          <div className="modal" onClick={(e) => e.stopPropagation()}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 16 }}>
              <span style={{ fontSize: 36 }}>{detail.cover}</span>
              <h3 style={{ fontFamily: 'var(--font-heading)', fontSize: 20, fontWeight: 600 }}>
                {detail.name}
              </h3>
            </div>
            <p style={{ color: 'var(--color-muted-foreground)', fontSize: 14, lineHeight: 1.6, marginBottom: 16 }}>
              {detail.description}
            </p>
            <div style={{ fontSize: 13, color: 'var(--color-muted-foreground)', marginBottom: 8, fontWeight: 700 }}>
              剧情预览：
            </div>
            <div style={{ maxHeight: 280, overflowY: 'auto' }}>
              {detailLoading ? (
                <p style={{ color: 'var(--color-muted-foreground)', fontSize: 13 }}>加载中…</p>
              ) : (
                Object.values(detail.nodes || {}).slice(0, 8).map((node) => (
                  <div
                    key={node.id}
                    style={{
                      padding: '8px 0',
                      borderBottom: '1px solid var(--color-border)',
                      fontSize: 13,
                      color: 'var(--color-foreground)',
                    }}
                  >
                    <span style={{ color: 'var(--color-primary)', fontWeight: 700 }}>
                      {node.type === 'choice' ? '选择' : node.type === 'ending' ? '结局' : '对话'}
                    </span>
                    {node.text && (
                      <span style={{ marginLeft: 8 }}>{String(node.text).slice(0, 42)}…</span>
                    )}
                    {node.ending_title && (
                      <span style={{ marginLeft: 8 }}>{node.ending_title}</span>
                    )}
                  </div>
                ))
              )}
            </div>
            <button className="btn btn-primary" style={{ marginTop: 18 }} onClick={() => enterGame(detail.id)}>
              开始游戏
            </button>
            <button className="btn btn-secondary" style={{ marginTop: 8 }} onClick={() => setDetail(null)}>
              关闭
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
