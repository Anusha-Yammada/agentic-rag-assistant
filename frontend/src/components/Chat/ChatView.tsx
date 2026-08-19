import React, { useState } from 'react';
import { Send, Bot, User, Cpu, BookOpen, Layers, Clock } from 'lucide-react';
import { ChatMessage, DocumentChunkSource } from '../../types';
import { api } from '../../services/api';
import { SourceDrawer } from './SourceDrawer';

export const ChatView: React.FC = () => {
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: 'welcome',
      role: 'assistant',
      content: 'Hello! I am your Agentic AI RAG Assistant orchestrating dynamic tool selection and vector retrieval via LangGraph. Ask me anything about your uploaded knowledge base documents or enterprise system status!',
      timestamp: new Date().toLocaleTimeString()
    }
  ]);

  const [activeSources, setActiveSources] = useState<DocumentChunkSource[]>([]);
  const [isDrawerOpen, setIsDrawerOpen] = useState(false);

  const handleSend = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim() || loading) return;

    const userMsg: ChatMessage = {
      id: Date.now().toString(),
      role: 'user',
      content: query,
      timestamp: new Date().toLocaleTimeString()
    };

    setMessages(prev => [...prev, userMsg]);
    const currentQuery = query;
    setQuery('');
    setLoading(true);

    try {
      const response = await api.sendChatMessage(currentQuery);
      
      const assistantMsg: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: response.final_answer,
        timestamp: new Date().toLocaleTimeString(),
        sources: response.sources,
        execution_steps: response.execution_steps,
        latency_ms: response.latency_ms
      };

      setMessages(prev => [...prev, assistantMsg]);
    } catch (err: any) {
      setMessages(prev => [...prev, {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: 'Error processing agent request. Please check backend status.',
        timestamp: new Date().toLocaleTimeString()
      }]);
    } finally {
      setLoading(false);
    }
  };

  const openSources = (sources: DocumentChunkSource[]) => {
    setActiveSources(sources);
    setIsDrawerOpen(true);
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: 'calc(100vh - 110px)', padding: '0 24px 24px' }}>
      <div className="glass-panel" style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
        
        {/* Messages Stream */}
        <div style={{ flex: 1, padding: '24px', overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '20px' }}>
          {messages.map((msg) => (
            <div key={msg.id} style={{
              display: 'flex',
              gap: '14px',
              justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start'
            }} className="animate-fade-in">
              
              {msg.role === 'assistant' && (
                <div style={{ width: '36px', height: '36px', borderRadius: '10px', background: 'linear-gradient(135deg, var(--primary), var(--accent-cyan))', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>
                  <Bot size={20} color="#fff" />
                </div>
              )}

              <div style={{
                maxWidth: '75%',
                background: msg.role === 'user' ? 'rgba(99, 102, 241, 0.25)' : 'rgba(255, 255, 255, 0.04)',
                border: msg.role === 'user' ? '1px solid var(--border-accent)' : '1px solid var(--border-color)',
                padding: '16px 20px',
                borderRadius: '14px',
                display: 'flex',
                flexDirection: 'column',
                gap: '12px'
              }}>
                <p style={{ fontSize: '0.95rem', lineHeight: 1.6, whiteSpace: 'pre-wrap' }}>{msg.content}</p>

                {/* Execution Trace Badge */}
                {msg.execution_steps && msg.execution_steps.length > 0 && (
                  <div style={{ background: 'rgba(0,0,0,0.3)', padding: '10px 14px', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.75rem', color: 'var(--accent-amber)', fontWeight: 600, marginBottom: '6px' }}>
                      <Cpu size={14} /> LangGraph Execution Trace ({msg.latency_ms} ms)
                    </div>
                    <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                      {msg.execution_steps.map((step, idx) => (
                        <span key={idx} style={{ fontSize: '0.75rem', background: 'rgba(255,255,255,0.06)', padding: '3px 8px', borderRadius: '6px', color: 'var(--text-muted)' }}>
                          {step.step} ({step.duration_ms}ms)
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {/* Source Badges */}
                {msg.sources && msg.sources.length > 0 && (
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginTop: '4px' }}>
                    <button
                      onClick={() => openSources(msg.sources!)}
                      style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '6px',
                        background: 'rgba(6, 182, 212, 0.15)',
                        color: 'var(--accent-cyan)',
                        border: '1px solid rgba(6, 182, 212, 0.3)',
                        padding: '6px 12px',
                        borderRadius: '6px',
                        fontSize: '0.8rem',
                        fontWeight: 600
                      }}
                    >
                      <BookOpen size={14} /> View {msg.sources.length} Cited Vector Source{msg.sources.length > 1 ? 's' : ''}
                    </button>
                  </div>
                )}

                <span style={{ fontSize: '0.7rem', color: 'var(--text-dim)', alignSelf: 'flex-end' }}>{msg.timestamp}</span>
              </div>

              {msg.role === 'user' && (
                <div style={{ width: '36px', height: '36px', borderRadius: '10px', background: 'rgba(255,255,255,0.1)', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>
                  <User size={20} color="#fff" />
                </div>
              )}
            </div>
          ))}

          {loading && (
            <div style={{ display: 'flex', gap: '12px', alignItems: 'center', color: 'var(--text-muted)', fontSize: '0.9rem' }}>
              <div style={{ width: '36px', height: '36px', borderRadius: '10px', background: 'var(--primary-glow)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                <Cpu size={20} className="animate-spin" color="var(--primary)" />
              </div>
              <span>LangGraph agent evaluating router node & retrieving context...</span>
            </div>
          )}
        </div>

        {/* Input Bar */}
        <form onSubmit={handleSend} style={{ padding: '16px 24px', borderTop: '1px solid var(--border-color)', display: 'flex', gap: '12px', background: 'rgba(0,0,0,0.2)' }}>
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Ask a question (e.g., 'What is our encryption policy?' or 'Check auth service system status')..."
            style={{
              flex: 1,
              background: 'rgba(255,255,255,0.05)',
              border: '1px solid var(--border-color)',
              borderRadius: '10px',
              padding: '12px 16px',
              color: '#ffffff',
              fontSize: '0.95rem'
            }}
          />
          <button type="submit" disabled={loading || !query.trim()} className="glow-btn" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Send size={18} /> Send
          </button>
        </form>

      </div>

      <SourceDrawer sources={activeSources} isOpen={isDrawerOpen} onClose={() => setIsDrawerOpen(false)} />
    </div>
  );
};
