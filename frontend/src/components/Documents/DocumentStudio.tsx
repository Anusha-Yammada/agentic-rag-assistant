import React, { useState, useEffect } from 'react';
import { Upload, FileText, Trash2, Plus, Database, CheckCircle2 } from 'lucide-react';
import { IndexedDocument } from '../../types';
import { api } from '../../services/api';

export const DocumentStudio: React.FC = () => {
  const [documents, setDocuments] = useState<IndexedDocument[]>([]);
  const [loading, setLoading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState<string | null>(null);

  // Manual raw text form
  const [filename, setFilename] = useState('');
  const [rawText, setRawText] = useState('');

  const fetchDocs = async () => {
    try {
      const res = await api.getDocuments();
      setDocuments(res.documents || []);
    } catch (e) {
      console.error(e);
    }
  };

  useEffect(() => {
    fetchDocs();
  }, []);

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (!e.target.files || e.target.files.length === 0) return;
    const file = e.target.files[0];
    setLoading(true);
    setUploadStatus(null);

    try {
      const res = await api.uploadDocument(file);
      setUploadStatus(`Successfully indexed "${file.name}" into ${res.chunks_indexed} chunks!`);
      fetchDocs();
    } catch (err: any) {
      setUploadStatus(`Upload failed: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleRawTextSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!filename.trim() || !rawText.trim()) return;

    setLoading(true);
    setUploadStatus(null);
    try {
      const res = await api.uploadRawText(filename, rawText);
      setUploadStatus(`Successfully indexed "${filename}" into ${res.chunks_indexed} chunks!`);
      setFilename('');
      setRawText('');
      fetchDocs();
    } catch (err: any) {
      setUploadStatus(`Upload failed: ${err.message}`);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (docId: string) => {
    try {
      await api.deleteDocument(docId);
      fetchDocs();
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <div style={{ padding: '0 24px 24px', display: 'flex', flexDirection: 'column', gap: '20px' }}>
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '24px' }}>
        
        {/* File Upload Box */}
        <div className="glass-panel" style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <h2 style={{ fontSize: '1.1rem', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Upload size={20} color="var(--primary)" /> Drag & Drop File Upload
          </h2>
          <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
            Upload synthetic PDF, TXT, MD, or JSON documents. They will be processed by LangChain text splitters and embedded into vector storage.
          </p>

          <label style={{
            border: '2px dashed var(--border-color)',
            borderRadius: '12px',
            padding: '36px',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
            gap: '12px',
            cursor: 'pointer',
            background: 'rgba(255,255,255,0.02)'
          }}>
            <Upload size={36} color="var(--accent-cyan)" />
            <span style={{ fontSize: '0.9rem', fontWeight: 500 }}>Select document to index</span>
            <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)' }}>Supported formats: .txt, .md, .json, .pdf</span>
            <input type="file" onChange={handleFileUpload} accept=".txt,.md,.json,.pdf" style={{ display: 'none' }} />
          </label>
        </div>

        {/* Manual Raw Text Ingestion */}
        <div className="glass-panel" style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <h2 style={{ fontSize: '1.1rem', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Plus size={20} color="var(--accent-cyan)" /> Direct Text / JSON Ingestion
          </h2>
          <form onSubmit={handleRawTextSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
            <input
              type="text"
              placeholder="Document Title (e.g. support_ticket_policy.txt)"
              value={filename}
              onChange={e => setFilename(e.target.value)}
              style={{
                background: 'rgba(255,255,255,0.05)',
                border: '1px solid var(--border-color)',
                borderRadius: '8px',
                padding: '10px 14px',
                color: '#fff',
                fontSize: '0.9rem'
              }}
            />
            <textarea
              rows={4}
              placeholder="Paste raw text or JSON content..."
              value={rawText}
              onChange={e => setRawText(e.target.value)}
              style={{
                background: 'rgba(255,255,255,0.05)',
                border: '1px solid var(--border-color)',
                borderRadius: '8px',
                padding: '10px 14px',
                color: '#fff',
                fontSize: '0.9rem',
                resize: 'none'
              }}
            />
            <button type="submit" disabled={loading || !filename || !rawText} className="glow-btn" style={{ alignSelf: 'flex-start' }}>
              Index Document
            </button>
          </form>
        </div>

      </div>

      {uploadStatus && (
        <div style={{
          background: 'rgba(16, 185, 129, 0.15)',
          border: '1px solid #10b981',
          padding: '12px 16px',
          borderRadius: '8px',
          color: '#10b981',
          fontSize: '0.9rem',
          display: 'flex',
          alignItems: 'center',
          gap: '8px'
        }}>
          <CheckCircle2 size={18} /> {uploadStatus}
        </div>
      )}

      {/* Indexed Document List */}
      <div className="glass-panel" style={{ padding: '24px' }}>
        <h2 style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Database size={20} color="var(--accent-emerald)" /> Indexed Knowledge Base ({documents.length} Documents)
        </h2>

        {documents.length === 0 ? (
          <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem', fontStyle: 'italic' }}>No documents currently in vector store.</p>
        ) : (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: '16px' }}>
            {documents.map((doc) => (
              <div key={doc.document_id} style={{
                background: 'rgba(255,255,255,0.03)',
                border: '1px solid var(--border-color)',
                borderRadius: '10px',
                padding: '16px',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                gap: '12px'
              }}>
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '6px' }}>
                    <span style={{ fontWeight: 600, fontSize: '0.95rem', color: '#fff' }}>{doc.title}</span>
                    <span style={{ fontSize: '0.75rem', background: 'rgba(99,102,241,0.2)', color: 'var(--primary)', padding: '2px 8px', borderRadius: '12px', fontWeight: 600 }}>
                      {doc.chunk_count} Chunks
                    </span>
                  </div>
                  <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', background: 'rgba(0,0,0,0.2)', padding: '8px', borderRadius: '6px' }}>
                    "{doc.sample_snippet}"
                  </p>
                </div>

                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderTop: '1px solid var(--border-color)', paddingTop: '10px' }}>
                  <span style={{ fontSize: '0.75rem', color: 'var(--text-dim)' }}>ID: {doc.document_id}</span>
                  <button onClick={() => handleDelete(doc.document_id)} style={{ background: 'transparent', color: '#f43f5e' }}>
                    <Trash2 size={16} />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
