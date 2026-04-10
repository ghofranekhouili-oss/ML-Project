import React from "react";
import { Link, useLocation } from "react-router-dom";
import {
  FiHome,
  FiDatabase,
  FiCpu,
  FiBarChart2,
  FiActivity,
} from "react-icons/fi";

export function Layout({ children }) {
  const location = useLocation();

  const navigation = [
    { path: "/", label: "Dashboard", icon: FiHome },
    { path: "/data", label: "Données", icon: FiDatabase },
    { path: "/training", label: "Entraînement", icon: FiCpu },
    { path: "/comparison", label: "Comparaison", icon: FiBarChart2 },
    { path: "/experiments", label: "Historique", icon: FiActivity },
  ];

  return (
    <div style={{ display: 'flex', height: '100vh', backgroundColor: '#f3f4f6' }}>
      {/* Sidebar */}
      <aside style={{
        width: '256px',
        backgroundColor: '#111827',
        color: 'white',
        boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)',
        display: 'flex',
        flexDirection: 'column'
      }}>
        <div style={{ padding: '24px' }}>
          <h1 style={{ fontSize: '24px', fontWeight: 'bold' }}>ML Interface</h1>
          <p style={{ fontSize: '12px', color: '#9ca3af', marginTop: '4px' }}>Student Performance</p>
        </div>

        <nav style={{ marginTop: '32px', display: 'flex', flexDirection: 'column', gap: '8px' }}>
          {navigation.map(({ path, label, icon: Icon }) => {
            const isActive = location.pathname === path;
            return (
              <Link
                key={path}
                to={path}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '12px',
                  padding: '12px 24px',
                  textDecoration: 'none',
                  color: isActive ? 'white' : '#d1d5db',
                  backgroundColor: isActive ? '#2563eb' : 'transparent',
                  transition: 'all 0.2s',
                  cursor: 'pointer'
                }}
                onMouseEnter={(e) => {
                  if (!isActive) {
                    e.target.style.backgroundColor = '#1f2937';
                  }
                }}
                onMouseLeave={(e) => {
                  if (!isActive) {
                    e.target.style.backgroundColor = 'transparent';
                  }
                }}
              >
                <Icon size={20} />
                <span>{label}</span>
              </Link>
            );
          })}
        </nav>
      </aside>

      {/* Main Content */}
      <main style={{
        flex: 1,
        overflow: 'auto',
        backgroundColor: '#f9fafb'
      }}>
        {children}
      </main>
    </div>
  );
}
