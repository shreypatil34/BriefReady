import type { AnalysisResult, HealthResponse } from "../types/analysis"

const API_BASE = (import.meta.env.VITE_API_BASE_URL ?? "").replace(/\/$/, "")

export class ApiError extends Error {
  status: number

  constructor(message: string, status: number) {
    super(message)
    this.name = "ApiError"
    this.status = status
  }
}

export async function analyzeProjectRequest(
  requestText: string
): Promise<AnalysisResult> {
  const response = await fetch(`${API_BASE}/api/analyze`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ request_text: requestText }),
  })

  if (!response.ok) {
    let message = "An error occurred during analysis. Please try again."
    try {
      const errBody = (await response.json()) as { detail?: string }
      if (errBody?.detail) {
        message = errBody.detail
      }
    } catch {
      // Ignore JSON parse errors on error response
    }
    throw new ApiError(message, response.status)
  }

  return (await response.json()) as AnalysisResult
}

export async function fetchHealthStatus(): Promise<HealthResponse> {
  const response = await fetch(`${API_BASE}/api/health`)
  if (!response.ok) {
    throw new ApiError("Health check failed", response.status)
  }
  return (await response.json()) as HealthResponse
}
