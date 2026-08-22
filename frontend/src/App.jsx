import { Routes, Route, Navigate, useLocation } from 'react-router-dom'
import Login from './pages/Login.jsx'
import Register from './pages/Register.jsx'
import GamePlaza from './pages/GamePlaza.jsx'
import GamePlay from './pages/GamePlay.jsx'
import GameResult from './pages/GameResult.jsx'
import Matches from './pages/Matches.jsx'
import Profile from './pages/Profile.jsx'
import MainLayout from './pages/MainLayout.jsx'
import './App.css'

function App() {
  return (
    <div className="app-shell">
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route element={<MainLayout />}>
          <Route path="/" element={<GamePlaza />} />
          <Route path="/matches" element={<Matches />} />
          <Route path="/profile" element={<Profile />} />
        </Route>
        <Route path="/games/:gameId" element={<GamePlay />} />
        <Route path="/games/:gameId/result" element={<GameResult />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </div>
  )
}

export default App
