import { ChatMessage, IndexedDocument, EvaluationMetrics } from '../types';

const API_BASE = '/api/v1';

export const api = {
  async getHealth() {
    const res = await fetch(`${API_BASE}/health`);
    return res.json();
  },

  async sendChatMessage(query: string, sessionId: string = 'default_session') {
    const res = await fetch(`${API_BASE}/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query, session_id: sessionId })
    });
    if (!res.ok) throw new Error('Failed to send chat message');
    return res.json();
  },

  async getDocuments(): Promise<{ documents: IndexedDocument[] }> {
    const res = await fetch(`${API_BASE}/documents`);
    if (!res.ok) throw new Error('Failed to fetch documents');
    return res.json();
  },

  async uploadDocument(file: File) {
    const formData = new FormData();
    formData.append('file', file);

    const res = await fetch(`${API_BASE}/documents/upload`, {
      method: 'POST',
      body: formData
    });
    if (!res.ok) throw new Error('Document upload failed');
    return res.json();
  },

  async uploadRawText(filename: string, content: string, mimeType: string = 'text/plain') {
    const res = await fetch(`${API_BASE}/documents/upload`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ raw_document: { filename, content, mime_type: mimeType } })
    });
    if (!res.ok) throw new Error('Raw document upload failed');
    return res.json();
  },

  async deleteDocument(documentId: string) {
    const res = await fetch(`${API_BASE}/documents/${documentId}`, {
      method: 'DELETE'
    });
    if (!res.ok) throw new Error('Document deletion failed');
    return res.json();
  },

  async getEvaluationMetrics(): Promise<EvaluationMetrics> {
    const res = await fetch(`${API_BASE}/evaluation/metrics`);
    if (!res.ok) throw new Error('Failed to fetch evaluation metrics');
    return res.json();
  }
};
