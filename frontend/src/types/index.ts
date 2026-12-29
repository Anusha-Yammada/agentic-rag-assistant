export interface DocumentChunkSource {
  id: string;
  document_id: string;
  title: string;
  content: string;
  score: number;
  metadata?: Record<string, any>;
}

export interface ExecutionStep {
  step: string;
  duration_ms: number;
  decision?: any;
  tools_called?: string[];
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  sources?: DocumentChunkSource[];
  execution_steps?: ExecutionStep[];
  latency_ms?: number;
  model?: string;
}

export interface IndexedDocument {
  document_id: string;
  title: string;
  chunk_count: number;
  sample_snippet: string;
}

export interface EvaluationMetrics {
  total_queries: number;
  avg_latency_ms: number;
  tool_usage_breakdown: Record<string, number>;
  avg_retrieval_score: number;
  failure_rate: number;
  recent_logs?: Array<{
    timestamp: string;
    query: string;
    latency_ms: number;
    tools_called: string[];
    source_count: number;
    avg_retrieval_score: number;
    status: string;
  }>;
}
