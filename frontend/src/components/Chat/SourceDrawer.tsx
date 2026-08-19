import React from 'react';
import { X, ExternalLink, Database, ShieldCheck } from 'lucide-react';
import { DocumentChunkSource } from '../../types';

interface SourceDrawerProps {
  sources: DocumentChunkSource[];
  isOpen: boolean;
  onClose: () => void;
}

export const SourceDrawer: React.FC<SourceDrawerProps> = ({ sources, isOpen, onClose }) => {
  if (!isOpen) return null;

  return (
    <div style={{
      position: 'fixed',
      top: 0,
      right: 0,
      bottom: 0,
      width: '420px',
      background: '#0d111a',
      borderLeft: '1px solid var(--border-color)',
      boxShadow: '-8px 0 32px rgba(0,0,0,0.5)',
      zIndex: 1000,
      display: 'flex',
      flexDirection: 'column',
      padding: '24px'
    }} className="animate-fade-in">
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '20px', borderBottom: '1px solid var(--border-color)', paddingBottom: '12px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Database size={20} color="var(--primary)" />
          <h2 style={{ fontSize: '1.1rem', fontWeight: 600 }}>Retrieved Vector Sources</h2>
        </div>
        <button onClick={onClose} style={{ background: 'transparent', color: 'var(--text-muted)', padding: '4px' }}>
          <X size={20} />
        </button>
      </div>

      <div style={{ flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '16px' }}>
        {sources.length === 0 ? (
          <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', fontStyle: 'italic' }}>No document chunks were retrieved for this response.</p>
        ) : (
          sources.map((src, idx) => (
            <div key={src.id || idx} style={{
              background: 'rgba(255,255,255,0.03)',
              border: '1px solid var(--border-color)',
              borderRadius: '10px',
              padding: '16px',
              display: 'flex',
              flexDirection: 'column',
              gap: '10px'
            }}>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <span style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--accent-cyan)' }}>{src.title}</span>
                <span style={{
                  fontSize: '0.75rem',
                  padding: '2px 8px',
                  borderRadius: '12px',
                  background: 'rgba(16, 185, 129, 0.15)',
                  color: '#10b981',
                  fontWeight: 600
                }}>
                  {(src.score * 100).toFixed(1)}% Match
                </span>
              </div>

              <p style={{ fontSize: '0.85rem', color: '#d1d5db', lineHeight: 1.5, background: 'rgba(0,0,0,0.2)', padding: '10px', borderRadius: '6px', fontFamily: 'var(--font-sans)' }}>
                "{src.content}"
              </p>

              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontSize: '0.75rem', color: 'var(--text-dim)' }}>
                <span>ID: {src.id}</span>
                <span style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                  <ShieldCheck size={12} color="#10b981" /> Verified Chunk
                </span>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
};
