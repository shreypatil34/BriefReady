import { Lock, ShieldCheck, X } from "lucide-react"

interface AboutPrivacyModalProps {
  isOpen: boolean
  onClose: () => void
}

export function AboutPrivacyModal({ isOpen, onClose }: AboutPrivacyModalProps) {
  if (!isOpen) return null

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="about-privacy-title"
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4 backdrop-blur-xs"
    >
      <div className="max-h-[90vh] w-full max-w-2xl overflow-y-auto rounded-2xl border border-slate-200 bg-white p-6 shadow-xl">
        <div className="mb-4 flex items-start justify-between gap-4 border-b border-slate-200 pb-4">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-indigo-50 text-indigo-600">
              <ShieldCheck className="h-5 w-5" />
            </div>
            <div>
              <h2
                id="about-privacy-title"
                className="text-lg font-bold text-slate-900"
              >
                About &amp; Privacy
              </h2>
              <p className="text-xs text-slate-500">
                BriefReady — Don't let AI guess your project scope.
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close About and Privacy modal"
            className="cursor-pointer rounded-lg p-1.5 text-slate-400 hover:bg-slate-100 hover:text-slate-700"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="space-y-5 text-sm leading-relaxed text-slate-700">
          <section className="space-y-1.5">
            <h3 className="font-semibold text-slate-900">How BriefReady Works</h3>
            <p>
              BriefReady separates explicitly stated client requirements from
              ambiguous phrasing and missing scope items. Every{" "}
              <span className="font-semibold text-emerald-700">Confirmed</span>{" "}
              and{" "}
              <span className="font-semibold text-amber-700">Unclear</span>{" "}
              finding is programmatically checked on the server to verify that
              its cited quote is an exact substring of your original request.
              Unsupported AI claims are rejected or downgraded, and unresolved
              fields in the brief remain marked{" "}
              <span className="font-mono text-xs bg-slate-100 px-1.5 py-0.5 rounded">
                To be confirmed
              </span>
              .
            </p>
          </section>

          <section className="space-y-2 rounded-xl border border-slate-200 bg-slate-50 p-4">
            <div className="flex items-center gap-2 font-semibold text-slate-900">
              <Lock className="h-4 w-4 text-indigo-600" />
              <span>Privacy &amp; Data Handling</span>
            </div>
            <ul className="list-disc space-y-1.5 pl-5 text-xs text-slate-600">
              <li>
                <strong>No database persistence:</strong> Client project
                requests and generated briefs are not stored in a database by
                default.
              </li>
              <li>
                <strong>Minimal logging:</strong> The backend avoids logging full
                raw client requests in standard logs or error messages.
              </li>
              <li>
                <strong>Prompt-injection defense:</strong> Pasted requests are
                treated strictly as untrusted data, wrapped in explicit
                delimiters, and escaped when rendered in the UI.
              </li>
              <li>
                <strong>Server-side keys only:</strong> If NVIDIA Nemotron is
                configured via environment variables on the server, requests are
                forwarded from the FastAPI backend—never directly from the
                browser.
              </li>
              <li>
                <strong>External AI provider limitation:</strong> When live AI
                mode is active, pasted text is transmitted to the configured
                NVIDIA API endpoint according to that provider's data-handling
                policy. Do not paste regulated secrets or confidential PII when
                using external hosted models.
              </li>
              <li>
                <strong>Sample Mode transparency:</strong> When no provider API
                key is configured or the external provider fails, BriefReady
                clearly labels output as deterministic{" "}
                <strong>Sample Mode</strong> rather than fabricating AI results.
              </li>
            </ul>
          </section>

          <section className="flex flex-wrap items-center justify-between gap-2 border-t border-slate-200 pt-4 text-xs text-slate-500">
            <span>Built by Shrey Kishor Patil (SHREYPATIL34)</span>
            <button
              type="button"
              onClick={onClose}
              className="cursor-pointer rounded-lg bg-indigo-600 px-4 py-1.5 font-semibold text-white hover:bg-indigo-700"
            >
              Close
            </button>
          </section>
        </div>
      </div>
    </div>
  )
}
