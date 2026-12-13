export type FindingStatus = "confirmed" | "unclear" | "missing"

export interface Finding {
  category: string
  status: FindingStatus
  detail: string
  evidence: string
  rationale: string
}

export interface AnalysisResult {
  original_request: string
  confirmed_findings: Finding[]
  unclear_findings: Finding[]
  missing_findings: Finding[]
  vague_language: string[]
  unresolved_decisions: string[]
  client_questions: string[]
  editable_brief: string
  deliverables_checklist: string[]
  analysis_mode?: "ai" | "sample"
  mode_notice?: string
  generated_at: string
}

export interface HealthResponse {
  status: "healthy" | "demo_mode" | "no_provider_key" | string
  timestamp: string
}
