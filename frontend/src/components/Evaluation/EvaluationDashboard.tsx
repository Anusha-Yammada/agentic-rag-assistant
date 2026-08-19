import React, { useState, useEffect } from 'react';
import { Activity, Clock, ShieldCheck, Wrench, AlertTriangle, RefreshCw } from 'lucide-react';
import { EvaluationMetrics } from '../../types';
import { api } from '../../services/api';

export const EvaluationDashboard: React.FC = () => {
  const [metrics, setMetrics] = useState<EvaluationMetrics | null>(null);

  const fetchMetrics = async () => {
    try {
      const data = await api.getEvaluationMetrics();
      setMetrics(data);
    } catch (e) {
      console.error(e);
    }
  };

  useEffect(() => {
    fetchMetrics();
  }, []);

  return (
    <div style={{ padding: '0 24px 24px', display: 'flex', flexDirection: 'column', gap: '24px' }}>
      
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <h2 style={{ fontSize: '1.2rem', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Activity size={22} color="var(--primary)" /> LLM & RAG Evaluation Metrics
        </h2>
        <button onClick={fetchMetrics} style={{ background: 'rgba(255,255,255,0.06)', color: '#fff', padding: '8px 14px', borderRadius: '8px', display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.85rem' }}>
          <RefreshCw size={14} /> Refresh Logs
        </button>
      </div>

      {/* Metric Cards */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '16px' }}>
        
        <div className="glass-panel" style={{ padding: '20px', display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Total Agent Runs</span>
          <span style={{ fontSize: '1.8rem', fontWeight: 700, color: '#ffffff' }}>{metrics?.total_queries || 0}</span>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)' }}>Recorded executions</span>
        </div>

        <div className="glass-panel" style={{ padding: '20px', display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Avg Latency</span>
          <span style={{ fontSize: '1.8rem', fontWeight: 700, color: 'var(--accent-cyan)' }}>{metrics?.avg_latency_ms || 0} ms</span>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)' }}>End-to-end graph duration</span>
        </div>

        <div className="glass-panel" style={{ padding: '20px', display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Avg Retrieval Precision</span>
          <span style={{ fontSize: '1.8rem', fontWeight: 700, color: '#10b981' }}>
            {((metrics?.avg_retrieval_score || 0) * 100).toFixed(1)}%
          </span>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)' }}>Cosine vector confidence</span>
        </div>

        <div className="glass-panel" style={{ padding: '20px', display: 'flex', flexDirection: 'column', gap: '8px' }}>
          <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Failure Rate</span>
          <span style={{ fontSize: '1.8rem', fontWeight: 700, color: metrics?.failure_rate ? '#f43f5e' : '#10b981' }}>
            {((metrics?.failure_rate || 0) * 100).toFixed(1)}%
          </span>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)' }}>Graph exceptions</span>
        </div>

      </div>

      {/* Tool Invocation Breakdown & Recent Logs */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 2fr', gap: '24px' }}>
        
        <div className="glass-panel" style={{ padding: '24px' }}>
          <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Wrench size={18} color="var(--accent-amber)" /> Tool Invocation Breakdown
          </h3>

          {!metrics?.tool_usage_breakdown || Object.keys(metrics.tool_usage_breakdown).length === 0 ? (
            <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', fontStyle: 'italic' }}>No tool executions logged yet.</p>
          ) : (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              {Object.entries(metrics.tool_usage_breakdown).map(([tool, count]) => (
                <div key={tool} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', background: 'rgba(255,255,255,0.03)', padding: '10px 14px', borderRadius: '8px' }}>
                  <span style={{ fontSize: '0.85rem', fontFamily: 'var(--font-mono)', color: 'var(--accent-cyan)' }}>{tool}</span>
                  <span style={{ fontWeight: 600, fontSize: '0.9rem', color: '#fff' }}>{count} calls</span>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="glass-panel" style={{ padding: '24px' }}>
          <h3 style={{ fontSize: '1rem', fontWeight: 600, marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Clock size={18} color="var(--primary)" /> Recent Evaluation Execution Logs
          </h3>

          {!metrics?.recent_logs || metrics.recent_logs.length === 0 ? (
            <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', fontStyle: 'italic' }}>No recent logs recorded.</p>
          ) : (
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '0.85rem' }}>
                <thead>
                  <tr style={{ borderBottom: '1px solid var(--border-color)', color: 'var(--text-muted)' }}>
                    <th style={{ padding: '8px' }}>Timestamp</th>
                    <th style={{ padding: '8px' }}>Query</th>
                    <th style={{ padding: '8px' }}>Latency</th>
                    <th style={{ padding: '8px' }}>Tools Called</th>
                    <th style={{ padding: '8px' }}>Retrieval Score</th>
                  </tr>
                </thead>
                <tbody>
                  {metrics.recent_logs.map((log, idx) => (
                    <tr key={idx} style={{ borderBottom: '1px solid rgba(255,255,255,0.04)' }}>
                      <td style={{ padding: '8px', color: 'var(--text-dim)' }}>{log.timestamp}</td>
                      <td style={{ padding: '8px', fontWeight: 500 }}>{log.query}</td>
                      <td style={{ padding: '8px', color: 'var(--accent-cyan)' }}>{log.latency_ms} ms</td>
                      <td style={{ padding: '8px', fontFamily: 'var(--font-mono)', fontSize: '0.75rem' }}>
                        {log.tools_called.join(', ') || 'Direct'}
                      </td>
                      <td style={{ padding: '8px', color: '#10b981', fontWeight: 600 }}>
                        {(log.avg_retrieval_score * 100).toFixed(1)}%
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

      </div>

    </div>
  );
};
