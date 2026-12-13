import { Quote } from "lucide-react"
import type { Finding, FindingStatus } from "../types/analysis"
import { StatusBadge } from "./StatusBadge"

const DOT_STYLES: Record<FindingStatus, string> = {
  confirmed: "bg-emerald-500",
  unclear: "bg-amber-500",
  missing: "bg-rose-500",
}

export function FindingItem({ finding }: { finding: Finding }) {
  return (
    <li className="rounded-lg border border-slate-200 bg-white p-4 shadow-xs transition hover:border-slate-300">
      <div className="flex items-start gap-3">
        <span
          className={`mt-2 h-2.5 w-2.5 shrink-0 rounded-full ${DOT_STYLES[finding.status]}`}
          aria-hidden="true"
        />
        <div className="min-w-0 flex-1 space-y-2">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span className="inline-flex items-center rounded-md bg-slate-100 px-2 py-0.5 text-xs font-medium capitalize text-slate-700">
              {finding.category.replace(/_/g, " ")}
            </span>
            <StatusBadge status={finding.status} />
          </div>

          <p className="text-sm font-medium text-slate-900 leading-snug">
            {finding.detail}
          </p>

          {finding.evidence && (
            <blockquote className="flex items-start gap-2 rounded-md border-l-2 border-indigo-400 bg-slate-50 px-3 py-2 text-xs text-slate-700">
              <Quote className="mt-0.5 h-3.5 w-3.5 shrink-0 text-indigo-500" />
              <span className="min-w-0 flex-1 font-mono break-words">"{finding.evidence}"</span>
            </blockquote>
          )}

          {finding.rationale && (
            <p className="text-xs text-slate-500">{finding.rationale}</p>
          )}
        </div>
      </div>
    </li>
  )
}
