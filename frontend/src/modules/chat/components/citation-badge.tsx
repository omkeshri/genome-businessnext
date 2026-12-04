import { useState } from "react";

interface CitationBadgeProps {
  documentId: string;
  section: string | null;
  quote: string | null;
}

export default function CitationBadge({
  documentId,
  section,
  quote,
}: CitationBadgeProps) {
  const [isExpanded, setIsExpanded] = useState(false);

  const label = section ? `${documentId} ${section}` : documentId;

  return (
    <span className="inline-block relative">
      <button
        type="button"
        onClick={() => quote && setIsExpanded(!isExpanded)}
        className={`
          inline-flex items-center gap-1 px-2 py-0.5 text-[11px] font-medium
          rounded-md border border-info/30 bg-info/10 text-info
          transition-all duration-150
          ${quote ? "hover:bg-info/20 hover:border-info/40 cursor-pointer" : "cursor-default"}
          ${isExpanded ? "bg-info/20 border-info/40" : ""}
        `}
      >
        <svg
          className="w-3 h-3 shrink-0"
          fill="none"
          viewBox="0 0 24 24"
          strokeWidth={2}
          stroke="currentColor"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            d="M19.5 14.25v-2.625a3.375 3.375 0 0 0-3.375-3.375h-1.5A1.125 1.125 0 0 1 13.5 7.125v-1.5a3.375 3.375 0 0 0-3.375-3.375H8.25m0 12.75h7.5m-7.5 3H12M10.5 2.25H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 0 0-9-9Z"
          />
        </svg>
        {label}
      </button>
      {isExpanded && quote && (
        <div
          className="absolute left-0 top-full mt-1.5 w-72 p-3 rounded-xl border shadow-lg animate-fade-in"
          style={{ zIndex: 1000, backgroundColor: "#fff", borderColor: "#cbd5e1" }}
        >
          <p style={{ fontSize: 10, fontWeight: 600, color: "#64748b", textTransform: "uppercase", letterSpacing: "0.05em", marginBottom: 6 }}>Source</p>
          <p style={{ fontSize: 13, color: "#0f172a", lineHeight: 1.6 }}>&ldquo;{quote}&rdquo;</p>
        </div>
      )}
    </span>
  );
}
