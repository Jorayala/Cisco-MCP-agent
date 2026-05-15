import React, { useState, useEffect } from 'react';
import { Header, ActiveView } from './components/Header';
import { Chat } from './components/Chat';
import { ForecastDashboard } from './components/ForecastDashboard';
import { AuditLogView } from './components/AuditLogView';
import './styles/index.css';

function App() {
  const [isDark, setIsDark] = useState<boolean>(() => {
    const stored = localStorage.getItem('theme');
    return stored ? stored === 'dark' : true; // default: dark
  });

  const [activeView, setActiveView] = useState<ActiveView>('chat');

  useEffect(() => {
    if (isDark) {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
    localStorage.setItem('theme', isDark ? 'dark' : 'light');
  }, [isDark]);

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
      <Header
        isDark={isDark}
        onToggle={() => setIsDark(prev => !prev)}
        activeView={activeView}
        onViewChange={setActiveView}
      />
      <div style={{ display: activeView === 'chat' ? 'block' : 'none' }}><Chat /></div>
      <div style={{ display: activeView === 'dashboard' ? 'block' : 'none' }}><ForecastDashboard /></div>
      <div style={{ display: activeView === 'audit' ? 'block' : 'none' }}><AuditLogView /></div>
    </div>
  );
}

export default App;
