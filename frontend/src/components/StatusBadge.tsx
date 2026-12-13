import type { FindingStatus } from "../types/analysis"

const STATUS_STYLES: Record<FindingStatus, string> = {
  confirmed: "bg-emerald-100 text-emerald-800 border-emerald-200",
  unclear: "bg-amber-100 text-amber-800 border-amber-200",
  missing: "bg-rose-100 text-rose-800 border-rose-200",
}

export function StatusBadge({ status }: { status: FindingStatus }) {
  const label = status.charAt(0).toUpperCase() + status.slice(1)
  return (
    <span
      className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold ${STATUS_STYLES[status]}`}
    >
      {label}
    </span>
  )
}
