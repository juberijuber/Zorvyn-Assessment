import { NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import './Navbar.css'

export default function Navbar() {
  const { user, logout, hasRole } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  const roleBadgeClass = {
    admin: 'badge-admin',
    analyst: 'badge-analyst',
    viewer: 'badge-viewer',
  }[user?.role] || ''

  return (
    <nav className="navbar">
      <div className="navbar-brand">
        <span className="navbar-logo">📊</span>
        <span className="navbar-title">FinanceHub</span>
      </div>

      <div className="navbar-links">
        {hasRole('analyst', 'admin') && (
          <NavLink to="/dashboard" className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}>
            Dashboard
          </NavLink>
        )}
        <NavLink to="/records" className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}>
          Records
        </NavLink>
        {hasRole('admin') && (
          <NavLink to="/users" className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}>
            Users
          </NavLink>
        )}
      </div>

      <div className="navbar-user">
        <span className="user-name">{user?.name}</span>
        <span className={`role-badge ${roleBadgeClass}`}>{user?.role}</span>
        <button className="logout-btn" onClick={handleLogout}>Logout</button>
      </div>
    </nav>
  )
}
