import { Outlet, NavLink, useNavigate } from 'react-router-dom'
import { useEffect } from 'react'
import { GamePadIcon, MatchIcon, UserIcon } from '../components/Icons'

export default function MainLayout() {
  const navigate = useNavigate()

  useEffect(() => {
    const userId = localStorage.getItem('userId')
    if (!userId) {
      navigate('/login', { replace: true })
    }
  }, [navigate])

  return (
    <div className="main-layout">
      <div className="main-content">
        <Outlet />
      </div>
      <nav className="bottom-tab">
        <NavLink to="/" end className={({ isActive }) => `tab-item ${isActive ? 'active' : ''}`}>
          <GamePadIcon size={22} />
          <span>游戏广场</span>
        </NavLink>
        <NavLink to="/matches" className={({ isActive }) => `tab-item ${isActive ? 'active' : ''}`}>
          <MatchIcon size={22} />
          <span>匹配</span>
        </NavLink>
        <NavLink to="/profile" className={({ isActive }) => `tab-item ${isActive ? 'active' : ''}`}>
          <UserIcon size={22} />
          <span>个人中心</span>
        </NavLink>
      </nav>
    </div>
  )
}
