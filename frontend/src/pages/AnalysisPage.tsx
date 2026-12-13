import { useState } from "react"
import {
  AlertTriangle,
  Check,
  CheckCircle2,
  ClipboardList,
  Copy,
  FileText,
  HelpCircle,
  Info,
  Pencil,
  RefreshCw,
  RotateCcw,
  Save,
  X,
  XCircle,
} from "lucide-react"
import { FindingItem } from "../components/FindingItem"
import { StatusBadge } from "../components/StatusBadge"
import { useCopyToClipboard } from "../hooks/useCopyToClipboard"
import type { AnalysisResult, Finding } from "../types/analysis"

type SectionTab =
  | "all"
  | "confirmed"
  | "unclear"
  | "missing"
  | "questions"
  | "brief"
  | "checklist"

interface CopyButtonProps {
  text: string
  id: string
  copiedKey: string | null
  onCopy: (text: string, id: string) => void
  label?: string
}

function CopyButton({
  text,
  id,
  copiedKey,
  onCopy,
  label = "Copy",
}: CopyButtonProps) {
  const isCopied = copiedKey === id
  return (
    <button
      type="button"
      onClick={() => onCopy(text, id)}
      className="inline-flex cursor-pointer items-center gap-1.5 rounded-md border border-slate-200 bg-white px-2.5 py-1 text-xs font-medium text-slate-700 transition hover:bg-slate-50"
    >
      {isCopied ? (
        <>
          <Check className="h-3.5 w-3.5 text-emerald-600" />
          <span className="text-emerald-700">Copied</span>
        </>
      ) : (
        <>
          <Copy className="h-3.5 w-3.5 text-slate-500" />
          <span>{label}</span>
        </>
      )}
    </button>
  )
}

function formatFindingsForCopy(title: string, items: Finding[]): string {
  if (items.length === 0) return `${title}: None`
  return [
    `${title} (${items.length}):`,
    ...items.map((f) =>
      f.evidence
        ? `- [${f.category}] ${f.detail} (Evidence: "${f.evidence}")`
        : `- [${f.category}] ${f.detail}`
    ),
  ].join("\n")
}

interface AnalysisPageProps {
  analysis: AnalysisResult
  onUpdateBrief: (newBrief: string) => void
  onRegenerateQuestions: () => void
  onStartNew: () => void
}

export function AnalysisPage({
  analysis,
  onUpdateBrief,
  onRegenerateQuestions,
  onStartNew,
}: AnalysisPageProps) {
  const { copiedKey, copy } = useCopyToClipboard()
  const [activeTab, setActiveTab] = useState<SectionTab>("all")
  const [isEditingBrief, setIsEditingBrief] = useState(false)
  const [briefDraft, setBriefDraft] = useState(analysis.editable_brief)
  const [checklistOverrides, setChecklistOverrides] = useState<
    Record<number, boolean>
  >({})

  const isItemChecked = (index: number, item: string): boolean => {
    if (index in checklistOverrides) {
      return checklistOverrides[index]
    }
    return !item.toLowerCase().includes("to be confirmed")
  }

  const toggleChecklistItem = (index: number, item: string) => {
    setChecklistOverrides((prev) => ({
      ...prev,
      [index]: !isItemChecked(index, item),
    }))
  }

  const handleStartEdit = () => {
    setBriefDraft(analysis.editable_brief)
    setIsEditingBrief(true)
  }

  const handleSaveBrief = () => {
    onUpdateBrief(briefDraft)
    setIsEditingBrief(false)
  }

  const handleCancelEdit = () => {
    setBriefDraft(analysis.editable_brief)
    setIsEditingBrief(false)
  }

  const tabs: { id: SectionTab; label: string; count?: number }[] = [
    { id: "all", label: "All Sections" },
    {
      id: "confirmed",
      label: "Confirmed",
      count: analysis.confirmed_findings.length,
    },
    {
      id: "unclear",
      label: "Unclear",
      count: analysis.unclear_findings.length,
    },
    {
      id: "missing",
      label: "Missing",
      count: analysis.missing_findings.length,
    },
    {
      id: "questions",
      label: "Questions",
      count: analysis.client_questions.length,
    },
    { id: "brief", label: "Brief" },
    {
      id: "checklist",
      label: "Checklist",
      count: analysis.deliverables_checklist.length,
    },
  ]

  const showSection = (tab: SectionTab) =>
    activeTab === "all" || activeTab === tab

  const fullReportText = [
    "BRIEFREADY ANALYSIS REPORT",
    `Mode: ${analysis.analysis_mode === "ai" ? "Live AI" : "Sample Mode (Deterministic)"}`,
    "",
    "ORIGINAL REQUEST:",
    analysis.original_request,
    "",
    formatFindingsForCopy("CONFIRMED", analysis.confirmed_findings),
    "",
    formatFindingsForCopy("UNCLEAR", analysis.unclear_findings),
    "",
    formatFindingsForCopy("MISSING", analysis.missing_findings),
    "",
    `VAGUE LANGUAGE: ${analysis.vague_language.length ? analysis.vague_language.join(", ") : "None"}`,
    "",
    "CLIENT QUESTIONS:",
    ...analysis.client_questions.map((q, i) => `${i + 1}. ${q}`),
    "",
    analysis.editable_brief,
    "",
    "DELIVERABLES CHECKLIST:",
    ...analysis.deliverables_checklist.map(
      (item, idx) => `${isItemChecked(idx, item) ? "[x]" : "[ ]"} ${item}`
    ),
  ].join("\n")

  const isSampleMode = analysis.analysis_mode !== "ai"

  return (
    <div className="space-y-6">
      {/* Sample Mode / Provider Notice */}
      {(isSampleMode || analysis.mode_notice) && (
        <div
          role="status"
          className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-xs text-amber-900"
        >
          <div className="flex items-center gap-2">
            <Info className="h-4 w-4 shrink-0 text-amber-600" />
            <span>
              <strong>
                {isSampleMode ? "Sample Mode:" : "AI Mode:"}
              </strong>{" "}
              {analysis.mode_notice ||
                "Generated by BriefReady's deterministic rule engine with strict substring evidence checks."}
            </span>
          </div>
          <span className="rounded-full border border-amber-300 bg-white px-2.5 py-0.5 text-[11px] font-semibold text-amber-800">
            {isSampleMode ? "Sample Mode" : "Live AI"}
          </span>
        </div>
      )}

      {/* Top Action Bar */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-slate-900">Analysis Results</h2>
          <p className="text-xs text-slate-500">
            Generated {new Date(analysis.generated_at).toLocaleString()}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <CopyButton
            text={fullReportText}
            id="full-report"
            copiedKey={copiedKey}
            onCopy={copy}
            label="Copy Full Report"
          />
          <button
            type="button"
            onClick={onStartNew}
            className="inline-flex cursor-pointer items-center gap-2 rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-sm font-medium text-slate-700 shadow-xs transition hover:bg-slate-50"
          >
            <RotateCcw className="h-4 w-4" />
            New Analysis
          </button>
        </div>
      </div>

      {/* Section Filter Tabs */}
      <div
        role="tablist"
        aria-label="Analysis sections"
        className="flex flex-wrap gap-2 border-b border-slate-200 pb-3"
      >
        {tabs.map((tab) => {
          const isActive = activeTab === tab.id
          return (
            <button
              key={tab.id}
              role="tab"
              aria-selected={isActive}
              type="button"
              onClick={() => setActiveTab(tab.id)}
              className={`inline-flex cursor-pointer items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                isActive
                  ? "bg-indigo-600 text-white shadow-xs"
                  : "border border-slate-200 bg-white text-slate-600 hover:bg-slate-50"
              }`}
            >
              <span>{tab.label}</span>
              {typeof tab.count === "number" && (
                <span
                  className={`rounded-full px-1.5 py-0.5 text-[11px] leading-none ${
                    isActive
                      ? "bg-indigo-500 text-white"
                      : "bg-slate-100 text-slate-700"
                  }`}
                >
                  {tab.count}
                </span>
              )}
            </button>
          )
        })}
      </div>

      {/* Side-by-side layout on desktop, stacked on mobile */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12 lg:items-start">
        {/* Left Sidebar: Original Request, Vague Language, Unresolved Decisions */}
        <aside className="min-w-0 space-y-5 lg:sticky lg:top-6 lg:col-span-4">
          <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
            <div className="mb-3 flex items-center justify-between gap-2">
              <h3 className="text-sm font-semibold text-slate-900">
                Original Request
              </h3>
              <CopyButton
                text={analysis.original_request}
                id="original-request"
                copiedKey={copiedKey}
                onCopy={copy}
              />
            </div>
            <p className="max-h-72 overflow-y-auto whitespace-pre-wrap break-words rounded-lg border border-slate-100 bg-slate-50 p-3 text-sm leading-relaxed text-slate-800">
              {analysis.original_request}
            </p>
          </div>

          <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
            <div className="mb-3 flex items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <AlertTriangle className="h-4 w-4 text-amber-500" />
                <h3 className="text-sm font-semibold text-slate-900">
                  Vague Language ({analysis.vague_language.length})
                </h3>
              </div>
              {analysis.vague_language.length > 0 && (
                <CopyButton
                  text={analysis.vague_language.join(", ")}
                  id="vague-language"
                  copiedKey={copiedKey}
                  onCopy={copy}
                />
              )}
            </div>
            {analysis.vague_language.length > 0 ? (
              <div className="flex flex-wrap gap-2">
                {analysis.vague_language.map((phrase, idx) => (
                  <span
                    key={`${phrase}-${idx}`}
                    className="rounded-full border border-amber-200 bg-amber-50 px-2.5 py-1 text-xs font-medium text-amber-800"
                  >
                    {phrase}
                  </span>
                ))}
              </div>
            ) : (
              <p className="text-xs text-slate-500">
                No tracked vague phrases detected.
              </p>
            )}
          </div>

          {analysis.unresolved_decisions.length > 0 && (
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
              <div className="mb-3 flex items-center justify-between gap-2">
                <h3 className="text-sm font-semibold text-slate-900">
                  Unresolved Decisions ({analysis.unresolved_decisions.length})
                </h3>
                <CopyButton
                  text={analysis.unresolved_decisions
                    .map((d) => `- ${d}`)
                    .join("\n")}
                  id="unresolved-decisions"
                  copiedKey={copiedKey}
                  onCopy={copy}
                />
              </div>
              <ul className="list-disc space-y-1.5 pl-4 text-xs text-slate-700">
                {analysis.unresolved_decisions.map((decision, idx) => (
                  <li key={`${decision}-${idx}`}>{decision}</li>
                ))}
              </ul>
            </div>
          )}
        </aside>

        {/* Right Main Content */}
        <div className="min-w-0 space-y-6 lg:col-span-8">
          {/* Confirmed Findings */}
          {showSection("confirmed") && (
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
              <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="h-5 w-5 text-emerald-600" />
                  <h3 className="text-base font-semibold text-slate-900">
                    Confirmed ({analysis.confirmed_findings.length})
                  </h3>
                </div>
                <div className="flex items-center gap-2">
                  <StatusBadge status="confirmed" />
                  {analysis.confirmed_findings.length > 0 && (
                    <CopyButton
                      text={formatFindingsForCopy(
                        "Confirmed",
                        analysis.confirmed_findings
                      )}
                      id="confirmed-findings"
                      copiedKey={copiedKey}
                      onCopy={copy}
                    />
                  )}
                </div>
              </div>

              {analysis.confirmed_findings.length > 0 ? (
                <ul className="space-y-3">
                  {analysis.confirmed_findings.map((f, idx) => (
                    <FindingItem
                      key={`confirmed-${idx}-${f.evidence}`}
                      finding={f}
                    />
                  ))}
                </ul>
              ) : (
                <p className="rounded-lg border border-dashed border-slate-200 p-4 text-sm text-slate-500">
                  No unambiguous requirements could be confirmed directly from the
                  request.
                </p>
              )}
            </div>
          )}

          {/* Unclear Findings */}
          {showSection("unclear") && (
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
              <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <AlertTriangle className="h-5 w-5 text-amber-500" />
                  <h3 className="text-base font-semibold text-slate-900">
                    Unclear ({analysis.unclear_findings.length})
                  </h3>
                </div>
                <div className="flex items-center gap-2">
                  <StatusBadge status="unclear" />
                  {analysis.unclear_findings.length > 0 && (
                    <CopyButton
                      text={formatFindingsForCopy(
                        "Unclear",
                        analysis.unclear_findings
                      )}
                      id="unclear-findings"
                      copiedKey={copiedKey}
                      onCopy={copy}
                    />
                  )}
                </div>
              </div>

              {analysis.unclear_findings.length > 0 ? (
                <ul className="space-y-3">
                  {analysis.unclear_findings.map((f, idx) => (
                    <FindingItem
                      key={`unclear-${idx}-${f.evidence}`}
                      finding={f}
                    />
                  ))}
                </ul>
              ) : (
                <p className="rounded-lg border border-dashed border-slate-200 p-4 text-sm text-slate-500">
                  No ambiguous phrases flagged.
                </p>
              )}
            </div>
          )}

          {/* Missing Findings */}
          {showSection("missing") && (
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
              <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <XCircle className="h-5 w-5 text-rose-500" />
                  <h3 className="text-base font-semibold text-slate-900">
                    Missing ({analysis.missing_findings.length})
                  </h3>
                </div>
                <div className="flex items-center gap-2">
                  <StatusBadge status="missing" />
                  {analysis.missing_findings.length > 0 && (
                    <CopyButton
                      text={formatFindingsForCopy(
                        "Missing",
                        analysis.missing_findings
                      )}
                      id="missing-findings"
                      copiedKey={copiedKey}
                      onCopy={copy}
                    />
                  )}
                </div>
              </div>

              {analysis.missing_findings.length > 0 ? (
                <ul className="space-y-3">
                  {analysis.missing_findings.map((f, idx) => (
                    <FindingItem
                      key={`missing-${idx}-${f.category}`}
                      finding={f}
                    />
                  ))}
                </ul>
              ) : (
                <p className="rounded-lg border border-dashed border-slate-200 p-4 text-sm text-slate-500">
                  All core scope areas were addressed.
                </p>
              )}
            </div>
          )}

          {/* Client Questions */}
          {showSection("questions") && (
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
              <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <HelpCircle className="h-5 w-5 text-indigo-600" />
                  <h3 className="text-base font-semibold text-slate-900">
                    Prioritized Client Questions (
                    {analysis.client_questions.length})
                  </h3>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={onRegenerateQuestions}
                    className="inline-flex cursor-pointer items-center gap-1.5 rounded-md border border-slate-200 bg-white px-2.5 py-1 text-xs font-medium text-slate-700 transition hover:bg-slate-50"
                  >
                    <RefreshCw className="h-3.5 w-3.5 text-slate-500" />
                    Regenerate
                  </button>
                  <CopyButton
                    text={analysis.client_questions
                      .map((q, i) => `${i + 1}. ${q}`)
                      .join("\n")}
                    id="client-questions"
                    copiedKey={copiedKey}
                    onCopy={copy}
                    label="Copy Questions"
                  />
                </div>
              </div>

              {analysis.client_questions.length > 0 ? (
                <ol className="space-y-2.5">
                  {analysis.client_questions.map((question, index) => (
                    <li
                      key={`question-${index}`}
                      className="flex gap-3 rounded-lg border border-slate-100 bg-slate-50 p-3 text-sm text-slate-800"
                    >
                      <span className="font-semibold text-indigo-600">
                        {index + 1}.
                      </span>
                      <span>{question}</span>
                    </li>
                  ))}
                </ol>
              ) : (
                <p className="text-sm text-slate-500">
                  No client questions generated.
                </p>
              )}
            </div>
          )}

          {/* Editable Brief */}
          {showSection("brief") && (
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
              <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <FileText className="h-5 w-5 text-indigo-600" />
                  <h3 className="text-base font-semibold text-slate-900">
                    Editable Brief
                  </h3>
                </div>

                <div className="flex items-center gap-2">
                  {isEditingBrief ? (
                    <>
                      <button
                        type="button"
                        onClick={handleSaveBrief}
                        className="inline-flex cursor-pointer items-center gap-1.5 rounded-md bg-indigo-600 px-2.5 py-1 text-xs font-medium text-white hover:bg-indigo-700"
                      >
                        <Save className="h-3.5 w-3.5" />
                        Save
                      </button>
                      <button
                        type="button"
                        onClick={handleCancelEdit}
                        className="inline-flex cursor-pointer items-center gap-1.5 rounded-md border border-slate-200 bg-white px-2.5 py-1 text-xs font-medium text-slate-700 hover:bg-slate-50"
                      >
                        <X className="h-3.5 w-3.5" />
                        Cancel
                      </button>
                    </>
                  ) : (
                    <>
                      <button
                        type="button"
                        onClick={handleStartEdit}
                        className="inline-flex cursor-pointer items-center gap-1.5 rounded-md border border-slate-200 bg-white px-2.5 py-1 text-xs font-medium text-slate-700 hover:bg-slate-50"
                      >
                        <Pencil className="h-3.5 w-3.5 text-slate-500" />
                        Edit
                      </button>
                      <CopyButton
                        text={analysis.editable_brief}
                        id="editable-brief"
                        copiedKey={copiedKey}
                        onCopy={copy}
                        label="Copy Brief"
                      />
                    </>
                  )}
                </div>
              </div>

              {isEditingBrief ? (
                <textarea
                  aria-label="Edit project brief"
                  rows={10}
                  value={briefDraft}
                  onChange={(e) => setBriefDraft(e.target.value)}
                  className="w-full resize-y rounded-lg border border-indigo-300 bg-white p-3.5 font-mono text-xs leading-relaxed text-slate-900 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
                />
              ) : (
                <pre className="whitespace-pre-wrap break-words rounded-lg border border-slate-100 bg-slate-50 p-4 font-sans text-sm leading-relaxed text-slate-800">
                  {analysis.editable_brief}
                </pre>
              )}
            </div>
          )}

          {/* Deliverables Checklist */}
          {showSection("checklist") && (
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs">
              <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
                <div>
                  <div className="flex items-center gap-2">
                    <ClipboardList className="h-5 w-5 text-indigo-600" />
                    <h3 className="text-base font-semibold text-slate-900">
                      Deliverables Checklist
                    </h3>
                  </div>
                  <p className="mt-0.5 text-xs text-slate-500">
                    Based on confirmed findings only
                  </p>
                </div>

                <CopyButton
                  text={analysis.deliverables_checklist
                    .map((item, idx) =>
                      `${isItemChecked(idx, item) ? "[x]" : "[ ]"} ${item}`
                    )
                    .join("\n")}
                  id="deliverables-checklist"
                  copiedKey={copiedKey}
                  onCopy={copy}
                  label="Copy Checklist"
                />
              </div>

              <div className="space-y-2">
                {analysis.deliverables_checklist.map((item, idx) => {
                  const isChecked = isItemChecked(idx, item)
                  return (
                    <label
                      key={`checklist-${idx}`}
                      className="flex cursor-pointer items-start gap-3 rounded-lg border border-slate-100 bg-slate-50 p-3 text-sm transition hover:bg-slate-100/70"
                    >
                      <input
                        type="checkbox"
                        checked={isChecked}
                        onChange={() => toggleChecklistItem(idx, item)}
                        className="mt-0.5 h-4 w-4 cursor-pointer rounded border-slate-300 text-indigo-600 focus:ring-indigo-500"
                      />
                      <span
                        className={
                          isChecked
                            ? "text-slate-700"
                            : "text-slate-600 italic"
                        }
                      >
                        {item}
                      </span>
                    </label>
                  )
                })}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
