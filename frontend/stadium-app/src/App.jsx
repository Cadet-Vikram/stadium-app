import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import UserApp from './pages/UserApp';
import AdminDashboard from './pages/AdminDashboard';

function App() {
  return (
    <Router>
      <div className="app-container">
        {/* Simple Switcher for Demo */}
        <div style={{ position: 'fixed', top: 10, right: 10, zIndex: 1000, display: 'flex', gap: '10px' }}>
            <Link to="/" style={{ color: '#fff', fontSize: '12px', textDecoration: 'none', background: 'rgba(0,0,0,0.5)', padding: '5px 10px', borderRadius: '5px' }}>User App</Link>
            <Link to="/admin" style={{ color: '#fff', fontSize: '12px', textDecoration: 'none', background: 'rgba(0,0,0,0.5)', padding: '5px 10px', borderRadius: '5px' }}>Admin Dashboard</Link>
        </div>

        <Routes>
          <Route path="/" element={<UserApp />} />
          <Route path="/admin" element={<AdminDashboard />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;
