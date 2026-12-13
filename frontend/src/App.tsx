import { useCallback, useEffect, useState } from "react"
import { FileCheck2, Shield } from "lucide-react"
import { AboutPrivacyModal } from "./components/AboutPrivacyModal"
import { AnalysisPage } from "./pages/AnalysisPage"
import { LandingPage } from "./pages/LandingPage"
import {
  analyzeProjectRequest,
  ApiError,
  fetchHealthStatus,
} from "./services/api"
import type { AnalysisResult } from "./types/analysis"

export default function App() {
  const [requestText, setRequestText] = useState("")
  const [analysis, setAnalysis] = useState<AnalysisResult | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [showResults, setShowResults] = useState(false)
  const [apiStatus, setApiStatus] = useState<string>("checking")
  const [isAboutOpen, setIsAboutOpen] = useState(false)

  useEffect(() => {
    let active = true
    fetchHealthStatus()
      .then((res) => {
        if (active) setApiStatus(res.status)
      })
      .catch(() => {
        if (active) setApiStatus("offline")
      })
    return () => {
      active = false
    }
  }, [])

  const handleAnalyze = useCallback(async () => {
    if (!requestText.trim()) {
      setError("Please enter a project request.")
      return
    }

    setIsLoading(true)
    setError(null)

    try {
      const result = await analyzeProjectRequest(requestText)
      setAnalysis(result)
      setShowResults(true)
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.message)
      } else {
        setError(
          "Could not reach the BriefReady API. Make sure the backend server is running."
        )
      }
    } finally {
      setIsLoading(false)
    }
  }, [requestText])

  const handleRegenerateQuestions = useCallback(() => {
    setAnalysis((prev) => {
      if (!prev) return prev

      const combinedText = [
        prev.original_request,
        ...prev.confirmed_findings.map((f) => f.detail),
        ...prev.unclear_findings.map((f) => f.detail),
      ]
        .join(" ")
        .toLowerCase()

      const candidates: string[] = []
      if (!combinedText.includes("page")) {
        candidates.push("How many pages or screens does the project require?")
      }
      if (
        (combinedText.includes("e-commerce") ||
          combinedText.includes("ecommerce") ||
          combinedText.includes("store")) &&
        !combinedText.includes("payment")
      ) {
        candidates.push(
          "Which payment methods and checkout gateways must be supported?"
        )
      }
      if (
        (combinedText.includes("e-commerce") ||
          combinedText.includes("ecommerce") ||
          combinedText.includes("store")) &&
        !combinedText.includes("shipping")
      ) {
        candidates.push(
          "What are the shipping regions, carrier integrations, and fulfillment rules?"
        )
      }
      if (
        !combinedText.includes("deadline") &&
        !combinedText.includes("launch")
      ) {
        candidates.push("What is the firm target launch date or deadline?")
      }
      if (!combinedText.includes("budget") && !combinedText.includes("$")) {
        candidates.push("What is the approved budget range for this project?")
      }
      if (!combinedText.includes("owner") && !combinedText.includes("content")) {
        candidates.push(
          "Who is responsible for providing final copy, images, and brand assets?"
        )
      }
      if (
        !combinedText.includes("accept") &&
        !combinedText.includes("sign-off")
      ) {
        candidates.push(
          "What acceptance criteria will determine final approval and sign-off?"
        )
      }
      if (prev.vague_language.length > 0) {
        candidates.push(
          `Can you provide measurable criteria or examples for: ${prev.vague_language.join(", ")}?`
        )
      }
      if (candidates.length === 0) {
        candidates.push(
          "Are there any third-party integrations, hosting constraints, or compliance requirements not yet listed?"
        )
      }

      return {
        ...prev,
        client_questions: candidates,
      }
    })
  }, [])

  const handleUpdateBrief = useCallback((newBrief: string) => {
    setAnalysis((prev) => (prev ? { ...prev, editable_brief: newBrief } : prev))
  }, [])

  const handleStartNew = useCallback(() => {
    setShowResults(false)
    setRequestText("")
    setError(null)
    setAnalysis(null)
  }, [])

  const statusBadge = () => {
    if (apiStatus === "healthy") {
      return (
        <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-200 bg-emerald-50 px-2.5 py-1 text-xs font-medium text-emerald-700">
          <span className="h-1.5 w-1.5 rounded-full bg-emerald-500" />
          AI Ready
        </span>
      )
    }
    if (apiStatus === "demo_mode" || apiStatus === "no_provider_key") {
      return (
        <span className="inline-flex items-center gap-1.5 rounded-full border border-amber-200 bg-amber-50 px-2.5 py-1 text-xs font-medium text-amber-800">
          <span className="h-1.5 w-1.5 rounded-full bg-amber-500" />
          Sample Mode
        </span>
      )
    }
    if (apiStatus === "offline") {
      return (
        <span className="inline-flex items-center gap-1.5 rounded-full border border-rose-200 bg-rose-50 px-2.5 py-1 text-xs font-medium text-rose-700">
          <span className="h-1.5 w-1.5 rounded-full bg-rose-500" />
          API Offline
        </span>
      )
    }
    return null
  }

  return (
    <div className="flex min-h-screen flex-col bg-slate-50 text-slate-900">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-2 px-4 py-3.5 sm:px-6">
          <button
            type="button"
            onClick={handleStartNew}
            className="flex cursor-pointer items-center gap-3 text-left"
          >
            <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-indigo-600 text-white shadow-xs">
              <FileCheck2 className="h-5 w-5" />
            </div>
            <div>
              <h1 className="text-lg font-bold leading-tight text-slate-900">
                BriefReady
              </h1>
              <p className="hidden text-xs text-slate-500 sm:block">
                Evidence-backed project briefs
              </p>
            </div>
          </button>

          <div className="flex flex-wrap items-center gap-2 sm:gap-3">
            {statusBadge()}
            <button
              type="button"
              onClick={() => setIsAboutOpen(true)}
              className="inline-flex cursor-pointer items-center gap-1.5 rounded-md border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
            >
              <Shield className="h-3.5 w-3.5 text-indigo-600" />
              <span className="hidden sm:inline">About &amp; Privacy</span>
              <span className="sm:hidden">Privacy</span>
            </button>
            {showResults && (
              <button
                type="button"
                onClick={handleStartNew}
                className="cursor-pointer rounded-md px-2.5 py-1.5 text-xs font-semibold text-indigo-600 hover:bg-indigo-50"
              >
                New Analysis
              </button>
            )}
          </div>
        </div>
      </header>

      <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-8 sm:px-6">
        {showResults && analysis ? (
          <AnalysisPage
            analysis={analysis}
            onUpdateBrief={handleUpdateBrief}
            onRegenerateQuestions={handleRegenerateQuestions}
            onStartNew={handleStartNew}
          />
        ) : (
          <LandingPage
            requestText={requestText}
            onChangeText={(val) => {
              setRequestText(val)
              if (error) setError(null)
            }}
            isLoading={isLoading}
            error={error}
            apiStatus={apiStatus}
            onAnalyze={handleAnalyze}
          />
        )}
      </main>

      <footer className="border-t border-slate-200 bg-white py-5 text-center text-xs text-slate-500">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-center gap-3 px-4">
          <span>BriefReady · SHREYPATIL34 (Shrey Kishor Patil)</span>
          <span>·</span>
          <button
            type="button"
            onClick={() => setIsAboutOpen(true)}
            className="cursor-pointer font-medium text-indigo-600 hover:underline"
          >
            About &amp; Privacy Policy
          </button>
        </div>
      </footer>

      <AboutPrivacyModal
        isOpen={isAboutOpen}
        onClose={() => setIsAboutOpen(false)}
      />
    </div>
  )
}
