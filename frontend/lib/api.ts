export interface SearchRequest {
  query: string;
  search_type?: "hybrid" | "semantic" | "keyword";
  limit?: number;
  offset?: number;
  source?: string | null;
  record_type?: string | null;
  date_start?: string | null;
  date_end?: string | null;
  creator?: string | null;
  subject?: string | null;
  historical_period?: string | null;
  entity_name?: string | null;
  semantic_weight?: number;
  keyword_weight?: number;
}

export interface MatchedEntityItem {
  name: string;
  entity_type: string | null;
  confidence: number | null;
}

export interface PreviewInformation {
  has_media: boolean;
  media_type: string | null;
  mime_type: string | null;
  storage_key: string | null;
  preview_url: string | null;
  access_url: string | null;
  page_number: number | null;
  file_size_bytes: number | null;
}

export interface DocumentSummary {
  id: string;
  title: string;
  description: string | null;
  source: string;
  source_id: string;
  record_type: string;
  source_url: string | null;
  status: string | null;
}

export interface SearchResultItem {
  document: DocumentSummary;
  relevance_score: number;
  matching_snippet: string;
  matched_metadata: Record<string, any>;
  source: string;
  entities: MatchedEntityItem[];
  available_preview_information: PreviewInformation;
  relevance_explanation: string;
  semantic_rank: number | null;
  keyword_rank: number | null;
  matching_chunk_index: number | null;
  page_number: number | null;
}

export interface SearchResponse {
  query: string;
  search_type: string;
  total_results: number;
  execution_time_ms: number;
  results: SearchResultItem[];
  facets: Record<string, any>;
}

export interface DocumentDetailResponse extends DocumentSummary {
  processing_stage: string;
  quality_score: number;
  created_at: string;
  updated_at: string;
  metadata: {
    creators: Array<{ name: string; role?: string }>;
    date_raw?: string | null;
    date_start?: string | null;
    date_end?: string | null;
    date_is_circa: boolean;
    locations: string[];
    language?: string | null;
    organization?: string | null;
    subjects: string[];
    rights: Record<string, any>;
    external_ids: Record<string, string>;
    raw_metadata: Record<string, any>;
    ai_metadata: Record<string, any>;
    provenance: Array<{
      provider?: string;
      model?: string;
      timestamp?: string;
      provenance?: string;
      confidence?: number;
    }>;
    confidence: number;
  } | null;
  media_assets: Array<{
    id: string;
    asset_role: string;
    media_type: string;
    mime_type: string;
    storage_key: string;
    access_url?: string | null;
    file_size_bytes?: number | null;
    page_number?: number | null;
  }>;
  entities_count: number;
  chunks_count: number;
}

export interface DocumentListResponse {
  items: DocumentSummary[];
  total: number;
  page: number;
  page_size: number;
}

export interface RecommendedDocumentItem {
  document: DocumentSummary;
  score: number;
  semantic_similarity: number;
  shared_entities: string[];
  shared_subjects: string[];
  shared_historical_period: string | null;
  explanation: string;
  preview: PreviewInformation;
}

export interface RecommendationResponse {
  source_document_id: string;
  total_recommendations: number;
  recommendations: RecommendedDocumentItem[];
}

export interface GraphNode {
  id: string;
  label: string;
  group: string;
  metadata: Record<string, any>;
}

export interface GraphEdge {
  source: string;
  target: string;
  relationship: string;
  confidence: number;
}

export interface GraphResponse {
  nodes: GraphNode[];
  edges: GraphEdge[];
}

export interface ArchiveStats {
  documents: number;
  media_assets: number;
  chunks: number;
  embeddings: number;
  entities: number;
  relationships: number;
  sources: Record<string, number>;
  record_types: Record<string, number>;
  status: string;
}

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "";

export async function executeSearch(req: SearchRequest): Promise<SearchResponse> {
  const resp = await fetch(`${API_BASE}/api/v1/search`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(req),
  });
  if (!resp.ok) {
    throw new Error(`Search failed: ${resp.status} ${resp.statusText}`);
  }
  return resp.json();
}

export async function getDocumentDetail(id: string): Promise<DocumentDetailResponse> {
  const resp = await fetch(`${API_BASE}/api/v1/documents/${id}`);
  if (!resp.ok) {
    throw new Error(`Failed to fetch document: ${resp.status} ${resp.statusText}`);
  }
  return resp.json();
}

export async function listDocuments(params: {
  page?: number;
  pageSize?: number;
  source?: string;
  status?: string;
} = {}): Promise<DocumentListResponse> {
  const q = new URLSearchParams();
  if (params.page) q.set("page", params.page.toString());
  if (params.pageSize) q.set("page_size", params.pageSize.toString());
  if (params.source) q.set("source", params.source);
  if (params.status) q.set("status", params.status);

  const resp = await fetch(`${API_BASE}/api/v1/documents?${q.toString()}`);
  if (!resp.ok) {
    throw new Error(`Failed to list documents: ${resp.status}`);
  }
  return resp.json();
}

export async function getRecommendations(documentId: string, limit: number = 5): Promise<RecommendationResponse> {
  const resp = await fetch(`${API_BASE}/api/v1/recommendations/${documentId}?limit=${limit}`);
  if (!resp.ok) {
    throw new Error(`Failed to fetch recommendations: ${resp.status}`);
  }
  return resp.json();
}

export async function getKnowledgeGraph(documentId?: string, limit: number = 150): Promise<GraphResponse> {
  const q = new URLSearchParams();
  q.set("limit", limit.toString());
  if (documentId) q.set("document_id", documentId);

  const resp = await fetch(`${API_BASE}/api/v1/graph?${q.toString()}`);
  if (!resp.ok) {
    throw new Error(`Failed to fetch graph: ${resp.status}`);
  }
  return resp.json();
}

export async function getArchiveStats(): Promise<ArchiveStats> {
  const resp = await fetch(`${API_BASE}/api/v1/stats`);
  if (!resp.ok) {
    throw new Error(`Failed to fetch stats: ${resp.status}`);
  }
  return resp.json();
}

export async function getHealthStatus(): Promise<any> {
  const resp = await fetch(`${API_BASE}/api/v1/health`);
  if (!resp.ok) {
    throw new Error(`Health check failed: ${resp.status}`);
  }
  return resp.json();
}

export interface DepositValidationRequest {
  sha256?: string;
  source?: string;
  source_id?: string;
  title?: string;
}

export interface DepositValidationResponse {
  is_duplicate: boolean;
  duplicate_type?: string | null;
  existing_document_id?: string | null;
  existing_title?: string | null;
  message: string;
}

export interface IngestResponse {
  is_duplicate: boolean;
  document_id?: string | null;
  title?: string | null;
  record_type?: string | null;
  source?: string | null;
  source_id?: string | null;
  status?: string | null;
  processing_stage?: string | null;
  chunks_count: number;
  entities_count: number;
  quality_score: number;
  message: string;
}

export async function validateDeposit(req: DepositValidationRequest): Promise<DepositValidationResponse> {
  const resp = await fetch(`${API_BASE}/api/v1/ingest/validate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(req),
  });
  if (!resp.ok) {
    throw new Error(`Validation failed: ${resp.status}`);
  }
  return resp.json();
}

export async function uploadRecord(formData: FormData): Promise<IngestResponse> {
  const resp = await fetch(`${API_BASE}/api/v1/ingest/upload`, {
    method: 'POST',
    body: formData,
  });
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({}));
    throw new Error(err.detail || `Upload failed with status ${resp.status}`);
  }
  return resp.json();
}

export async function importExternalRecord(payload: {
  source: string;
  source_id: string;
  record_type?: string;
}): Promise<IngestResponse> {
  const resp = await fetch(`${API_BASE}/api/v1/ingest/external`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({}));
    throw new Error(err.detail || `Import failed with status ${resp.status}`);
  }
  return resp.json();
}

export type HealthResponse = any;
export const fetchHealthStatus = getHealthStatus;

// ---------------------------------------------------------------------------
// Phase 3: Cultural Intelligence, Assessments, HITL & Observability APIs
// ---------------------------------------------------------------------------

export interface AssessmentFrameworkItem {
  id: string;
  framework_code: string;
  name: string;
  description: string | null;
  is_enabled: boolean;
  status: string;
  specification_status: string;
  rubrics_count: number;
  approved_rubric_available: boolean;
}

export interface AssessmentRunItem {
  run_id: string;
  framework_code: string;
  framework_name: string;
  run_status: string;
  assessor_type: string;
  assessor_id: string;
  model_version?: string | null;
  aggregate_score: number | null;
  evaluation_summary: string | null;
  execution_blocked_reason: string | null;
  created_at: string;
  dimensions: Array<{
    name: string;
    score: number | null;
    confidence: number | null;
    evidence_snippets: any[];
    notes?: string | null;
  }>;
  reviews: Array<{
    id: string;
    reviewer_id: string;
    action: string;
    comments?: string | null;
    reviewed_at: string;
  }>;
}

export interface MetadataReviewItem {
  id: string;
  reviewer_id: string;
  reviewer_role: string;
  target_field: string;
  action: "APPROVE" | "CORRECT" | "REJECT";
  original_value: any;
  reviewed_value: any;
  rationale?: string | null;
  status: string;
  created_at: string;
  applied_at?: string | null;
}

export interface ObservabilityMetrics {
  timestamp: string;
  documents: {
    total: number;
    by_status: Record<string, number>;
    success_rate_pct: number;
  };
  search_outbox_queue: {
    pending_events: number;
    in_flight_processing: number;
    published_events: number;
    dead_letter_quarantined: number;
    queue_healthy: boolean;
  };
  collection_batches: {
    total: number;
    by_status: Record<string, number>;
  };
  background_jobs: {
    total: number;
    by_status: Record<string, number>;
  };
  elasticsearch_cluster: {
    is_connected: boolean;
    status: string;
  };
}

export async function fetchAssessmentFrameworks(): Promise<AssessmentFrameworkItem[]> {
  const resp = await fetch(`${API_BASE}/api/v1/assessments/frameworks`);
  if (!resp.ok) throw new Error(`Failed to load frameworks: ${resp.status}`);
  return resp.json();
}

export interface ArchiveAssessmentRunSummary {
  run_id: string;
  document_id: string;
  document_title: string;
  framework_code: string;
  framework_name: string;
  run_status: string;
  assessor_type: string;
  assessor_id: string;
  model_version?: string | null;
  aggregate_score: number | null;
  evaluation_summary: string | null;
  execution_blocked_reason: string | null;
  created_at: string;
  dimensions_count: number;
  reviews_count: number;
}

export async function fetchAllAssessmentRuns(params?: {
  framework_code?: string;
  run_status?: string;
  limit?: number;
  offset?: number;
}): Promise<ArchiveAssessmentRunSummary[]> {
  const query = new URLSearchParams();
  if (params?.framework_code) query.append("framework_code", params.framework_code);
  if (params?.run_status) query.append("run_status", params.run_status);
  if (params?.limit) query.append("limit", params.limit.toString());
  if (params?.offset) query.append("offset", params.offset.toString());

  const resp = await fetch(`${API_BASE}/api/v1/assessments/runs?${query.toString()}`);
  if (!resp.ok) throw new Error(`Failed to fetch assessment runs: ${resp.status}`);
  return resp.json();
}

export async function fetchDocumentAssessments(documentId: string): Promise<AssessmentRunItem[]> {
  const resp = await fetch(`${API_BASE}/api/v1/assessments/documents/${documentId}`);
  if (!resp.ok) throw new Error(`Failed to fetch document assessments: ${resp.status}`);
  return resp.json();
}

export async function triggerAssessment(
  documentId: string,
  frameworkCode: string,
  assessorId?: string,
): Promise<any> {
  const resp = await fetch(`${API_BASE}/api/v1/assessments/runs`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      document_id: documentId,
      framework_code: frameworkCode,
      assessor_id: assessorId || "curator_ui",
      assessor_type: "HUMAN",
    }),
  });
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({}));
    throw new Error(err.detail || `Assessment request failed with status ${resp.status}`);
  }
  return resp.json();
}

export async function fetchPendingCuration(limit: number = 50, offset: number = 0): Promise<any[]> {
  const resp = await fetch(`${API_BASE}/api/v1/curation/pending?limit=${limit}&offset=${offset}`);
  if (!resp.ok) throw new Error(`Failed to fetch curation queue: ${resp.status}`);
  return resp.json();
}

export async function submitCurationReview(payload: {
  document_id: string;
  target_field: string;
  action: "APPROVE" | "CORRECT" | "REJECT";
  reviewed_value?: any;
  rationale?: string;
}): Promise<any> {
  const resp = await fetch(`${API_BASE}/api/v1/curation/reviews`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({}));
    throw new Error(err.detail || `Curation submission failed: ${resp.status}`);
  }
  return resp.json();
}

export async function fetchCurationHistory(documentId: string): Promise<MetadataReviewItem[]> {
  const resp = await fetch(`${API_BASE}/api/v1/curation/documents/${documentId}/history`);
  if (!resp.ok) throw new Error(`Failed to fetch curation history: ${resp.status}`);
  return resp.json();
}

export async function fetchObservabilityMetrics(): Promise<ObservabilityMetrics> {
  const resp = await fetch(`${API_BASE}/api/v1/observability/metrics`);
  if (!resp.ok) throw new Error(`Failed to fetch observability metrics: ${resp.status}`);
  return resp.json();
}

export async function fetchCulturalSummary(): Promise<any> {
  const resp = await fetch(`${API_BASE}/api/v1/cultural/summary`);
  if (!resp.ok) throw new Error(`Failed to fetch cultural summary: ${resp.status}`);
  return resp.json();
}

export async function seedCulturalDataset(): Promise<any> {
  const resp = await fetch(`${API_BASE}/api/v1/cultural/seed`, { method: "POST" });
  if (!resp.ok) throw new Error(`Failed to seed cultural dataset: ${resp.status}`);
  return resp.json();
}

export async function uploadBatchPackage(formData: FormData): Promise<any> {
  const resp = await fetch(`${API_BASE}/api/v1/batches/upload`, {
    method: "POST",
    body: formData,
  });
  if (!resp.ok) {
    const err = await resp.json().catch(() => ({}));
    throw new Error(err.detail || `Batch upload failed: ${resp.status}`);
  }
  return resp.json();
}

export async function fetchBatchDetails(batchId: string): Promise<any> {
  const resp = await fetch(`${API_BASE}/api/v1/batches/${batchId}`);
  if (!resp.ok) throw new Error(`Failed to fetch batch details: ${resp.status}`);
  return resp.json();
}

export async function retryBatch(batchId: string): Promise<any> {
  const resp = await fetch(`${API_BASE}/api/v1/batches/${batchId}/retry`, { method: "POST" });
  if (!resp.ok) throw new Error(`Batch retry failed: ${resp.status}`);
  return resp.json();
}
