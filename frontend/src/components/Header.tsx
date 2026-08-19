import React from 'react';
import { Bot, FileText, BarChart3, Activity } from 'lucide-react';

interface HeaderProps {
  activeTab: 'chat' | 'documents' | 'evaluation';
  setActiveTab: (tab: 'chat' | 'documents' | 'evaluation') => void;
  isBackendHealthy: boolean;
}

export const Header: React.FC<HeaderProps> = ({ activeTab, setActiveTab, isBackendHealthy }) => {
  return (
    <header className="glass-panel" style={{ margin: '16px 24px', padding: '14px 24px', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
        <div style={{ background: 'linear-gradient(135deg, #6366f1, #06b6d4)', padding: '10px', borderRadius: '10px', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <Bot size={22} color="#ffffff" />
        </div>
        <div>
          <h1 style={{ fontSize: '1.25rem', fontWeight: 700, background: 'linear-gradient(90deg, #ffffff, #9ca3af)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
            Agentic AI RAG Assistant
          </h1>
          <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
            LangGraph Orchestrated • Vector Search • Source Attribution
          </p>
        </div>
      </div>

      <nav style={{ display: 'flex', alignItems: 'center', gap: '8px', background: 'rgba(0,0,0,0.3)', padding: '4px', borderRadius: '10px', border: '1px solid var(--border-color)' }}>
        <button
          onClick={() => setActiveTab('chat')}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            padding: '8px 16px',
            borderRadius: '8px',
            fontSize: '0.9rem',
            fontWeight: 500,
            color: activeTab === 'chat' ? '#ffffff' : 'var(--text-muted)',
            background: activeTab === 'chat' ? 'var(--primary)' : 'transparent'
          }}
        >
          <Bot size={16} /> Agent Chat
        </button>

        <button
          onClick={() => setActiveTab('documents')}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            padding: '8px 16px',
            borderRadius: '8px',
            fontSize: '0.9rem',
            fontWeight: 500,
            color: activeTab === 'documents' ? '#ffffff' : 'var(--text-muted)',
            background: activeTab === 'documents' ? 'var(--primary)' : 'transparent'
          }}
        >
          <FileText size={16} /> Knowledge Base
        </button>

        <button
          onClick={() => setActiveTab('evaluation')}
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
            padding: '8px 16px',
            borderRadius: '8px',
            fontSize: '0.9rem',
            fontWeight: 500,
            color: activeTab === 'evaluation' ? '#ffffff' : 'var(--text-muted)',
            background: activeTab === 'evaluation' ? 'var(--primary)' : 'transparent'
          }}
        >
          <BarChart3 size={16} /> Evaluation Logs
        </button>
      </nav>

      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', fontSize: '0.85rem', color: 'var(--text-muted)' }}>
        <Activity size={16} color={isBackendHealthy ? '#10b981' : '#f43f5e'} />
        <span>Backend: <strong style={{ color: isBackendHealthy ? '#10b981' : '#f43f5e' }}>{isBackendHealthy ? 'Online' : 'Offline'}</strong></span>
      </div>
    </header>
  );
};
