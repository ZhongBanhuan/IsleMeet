import { useEffect, useState, useRef } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { getGame, submitAnswers } from '../api'
import { StarIcon, ChevronDownIcon, ArrowLeftIcon } from '../components/Icons'

export default function GamePlay() {
  const { gameId } = useParams()
  const navigate = useNavigate()
  const [game, setGame] = useState(null)
  const [currentNodeId, setCurrentNodeId] = useState(null)
  const [answers, setAnswers] = useState([]) // [{node_id, option_id}]
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')
  const topRef = useRef(null)

  useEffect(() => {
    const gender = localStorage.getItem('gender')
    const userId = localStorage.getItem('userId')
    if (!userId) {
      navigate('/login')
      return
    }
    setLoading(true)
    getGame(gameId, gender)
      .then((g) => {
        setGame(g)
        setCurrentNodeId(g.start_node)
      })
      .catch(() => setError('游戏加载失败'))
      .finally(() => setLoading(false))
  }, [gameId, navigate])

  const currentNode = game && currentNodeId ? game.nodes[currentNodeId] : null

  // 点击"继续"前进
  const handleContinue = () => {
    if (!currentNode || !currentNode.next) return
    scrollToTop()
    setCurrentNodeId(currentNode.next)
  }

  // 选择选项
  const handleSelect = (option) => {
    const newAnswer = { node_id: currentNode.id, option_id: option.id }
    setAnswers((prev) => [...prev, newAnswer])
    if (currentNode.type === 'ending') return
    scrollToTop()
    setCurrentNodeId(option.next)
  }

  const scrollToTop = () => {
    if (topRef.current) topRef.current.scrollIntoView({ behavior: 'smooth' })
  }

  // 到达结局 -> 提交答案
  const handleFinish = () => {
    setSubmitting(true)
    submitAnswers(gameId, { user_id: localStorage.getItem('userId'), answers })
      .then((res) => {
        // 把结果存 sessionStorage 供结果页使用
        sessionStorage.setItem('lastResult', JSON.stringify(res))
        navigate(`/games/${gameId}/result`)
      })
      .catch(() => setError('提交失败，请重试'))
      .finally(() => setSubmitting(false))
  }

  if (loading) {
    return (
      <div className="game-play">
        <p style={{ textAlign: 'center', marginTop: 40, color: '#fff' }}>加载剧情中…</p>
      </div>
    )
  }

  if (error) {
    return (
      <div className="game-play">
        <p style={{ textAlign: 'center', marginTop: 40, color: '#fff' }}>{error}</p>
        <button className="btn" style={{ margin: '20px auto', display: 'block' }} onClick={() => navigate('/')}>
          返回广场
        </button>
      </div>
    )
  }

  if (!currentNode) {
    return (
      <div className="game-play">
        <p style={{ textAlign: 'center', marginTop: 40, color: '#fff' }}>剧情节点丢失</p>
      </div>
    )
  }

  return (
    <div className="game-play">
      <div ref={topRef} />
      <div className="game-header">
        <button className="back" onClick={() => navigate('/')}>
          <ArrowLeftIcon size={16} /> 退出
        </button>
        <span className="title">{game.name}</span>
      </div>

      <div className="scene">
        {currentNode.type === 'ending' ? (
          <div className="ending-screen">
            <StarIcon size={56} className="end-icon" />
            <div className="title">{currentNode.ending_title || '结局'}</div>
            <div className="sub">你的这次旅程到此结束</div>
          </div>
        ) : (
          <>
            {currentNode.speaker && <div className="speaker">{currentNode.speaker}</div>}
            <div className="dialog-text" key={currentNodeId}>
              {currentNode.text}
            </div>
            {currentNode.type === 'dialog' && (
              <div className="continue-hint" onClick={handleContinue}>
                点击继续 <ChevronDownIcon size={16} />
              </div>
            )}
          </>
        )}
      </div>

      {currentNode.type === 'choice' && (
        <div className="options">
          {currentNode.options.map((opt) => (
            <button
              key={opt.id}
              className="option-btn"
              onClick={() => handleSelect(opt)}
            >
              {opt.text}
            </button>
          ))}
        </div>
      )}

      {currentNode.type === 'ending' && (
        <div style={{ padding: '0 22px 24px' }}>
          <button className="btn btn-accent" onClick={handleFinish} disabled={submitting}>
            {submitting ? '匹配中…' : '查看匹配结果'}
          </button>
        </div>
      )}
    </div>
  )
}
