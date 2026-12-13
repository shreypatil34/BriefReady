import { AlertCircle, Loader2, ShieldCheck, Sparkles } from "lucide-react"

const DEMO_SCENARIO_EXAMPLE =
  "Build a modern e-commerce website for my clothing brand. It should be ready quickly. I will provide the product images."

const DETAILED_EXAMPLE =
  "Build a modern website for a real estate agency. The site should have a homepage, about page, and contact page. Include a gallery section for property listings. Deadline is flexible but should be completed within 3 months. Budget is approximately $10,000. Content will be provided by the client."

const MAX_CHARS = 10000

interface LandingPageProps {
  requestText: string
  onChangeText: (value: string) => void
  isLoading: boolean
  error: string | null
  apiStatus: string
  onAnalyze: () => void
}

export function LandingPage({
  requestText,
  onChangeText,
  isLoading,
  error,
  apiStatus,
  onAnalyze,
}: LandingPageProps) {
  const charCount = requestText.length
  const remainingChars = MAX_CHARS - charCount
  const isSampleMode =
    apiStatus === "demo_mode" || apiStatus === "no_provider_key"

  return (
    <section className="mx-auto max-w-3xl space-y-6">
      <div className="space-y-2 text-center sm:text-left">
        <div className="inline-flex items-center gap-1.5 rounded-full border border-indigo-200 bg-indigo-50 px-3 py-1 text-xs font-medium text-indigo-700">
          <ShieldCheck className="h-3.5 w-3.5" />
          Evidence-First Scope Analysis
        </div>
        <h2 className="text-3xl font-bold tracking-tight text-slate-900">
          Don't let AI guess your project scope.
        </h2>
        <p className="text-sm text-slate-600">
          Paste a client request below to separate confirmed requirements from vague
          language and missing details—with verbatim evidence for every finding.
        </p>
      </div>

      {isSampleMode && (
        <div className="rounded-xl border border-amber-200 bg-amber-50/80 px-4 py-3 text-xs text-amber-900">
          <strong>Sample Mode Active:</strong> No external NVIDIA API key is
          configured on the server. Analysis runs using BriefReady's
          deterministic local rule engine and will be labeled as Sample Mode.
        </div>
      )}

      {/* Request Input Card */}
      <form
        onSubmit={(e) => {
          e.preventDefault()
          onAnalyze()
        }}
        className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm"
      >
        <label
          htmlFor="project-request-input"
          className="mb-2 block text-sm font-semibold text-slate-800"
        >
          Paste Project Request
        </label>

        <textarea
          id="project-request-input"
          rows={7}
          value={requestText}
          onChange={(e) => onChangeText(e.target.value)}
          placeholder="Paste your raw client email, message, or RFP snippet here..."
          maxLength={MAX_CHARS}
          className="w-full resize-y rounded-lg border border-slate-300 bg-slate-50/50 p-3.5 text-sm text-slate-900 placeholder:text-slate-400 focus:border-indigo-500 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
        />

        <div className="mt-2 flex flex-wrap items-center justify-between gap-2 text-xs text-slate-500">
          <span>{charCount.toLocaleString()} characters entered</span>
          <span>{remainingChars.toLocaleString()} remaining</span>
        </div>

        {error && (
          <div
            role="alert"
            className="mt-4 flex items-center gap-2 rounded-lg border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-sm text-rose-700"
          >
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}

        <button
          type="submit"
          disabled={isLoading}
          className="mt-4 inline-flex w-full cursor-pointer items-center justify-center gap-2 rounded-lg bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-xs transition hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-60"
        >
          {isLoading ? (
            <>
              <Loader2 className="h-4 w-4 animate-spin" />
              Analyzing...
            </>
          ) : (
            <>
              <Sparkles className="h-4 w-4" />
              Analyse Request
            </>
          )}
        </button>

        {!requestText.trim() && !error && (
          <p className="mt-2.5 text-center text-xs text-slate-400">
            Paste a project request or load an example below to get started.
          </p>
        )}
      </form>

      {/* Example Requests */}
      <div className="grid gap-4 sm:grid-cols-2">
        <div className="flex flex-col justify-between rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
          <div>
            <h3 className="text-sm font-semibold text-slate-800">
              Demo Scenario: Clothing E-Commerce
            </h3>
            <p className="mt-2 text-xs leading-relaxed text-slate-600">
              {DEMO_SCENARIO_EXAMPLE}
            </p>
          </div>
          <button
            type="button"
            onClick={() => onChangeText(DEMO_SCENARIO_EXAMPLE)}
            className="mt-4 cursor-pointer self-start text-xs font-semibold text-indigo-600 hover:text-indigo-700 hover:underline"
          >
            Use example
          </button>
        </div>

        <div className="flex flex-col justify-between rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
          <div>
            <h3 className="text-sm font-semibold text-slate-800">
              Example: Real Estate Website
            </h3>
            <p className="mt-2 text-xs leading-relaxed text-slate-600">
              {DETAILED_EXAMPLE}
            </p>
          </div>
          <button
            type="button"
            onClick={() => onChangeText(DETAILED_EXAMPLE)}
            className="mt-4 cursor-pointer self-start text-xs font-semibold text-indigo-600 hover:text-indigo-700 hover:underline"
          >
            Use detailed example
          </button>
        </div>
      </div>
    </section>
  )
}
