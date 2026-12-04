import { useState, useEffect } from "react";

const KEYWORDS = [
  "Thinking",
  "Retrieving",
  "Analyzing",
  "Verifying",
  "Grounding",
  "Formulating",
];

export default function TypingIndicator() {
  const [index, setIndex] = useState(0);

  useEffect(() => {
    const interval = setInterval(() => {
      setIndex((prev) => (prev + 1) % KEYWORDS.length);
    }, 2500);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="flex items-start gap-3 animate-slide-up">
      <div className="w-9 h-9 rounded-xl bg-[#da7756]/10 flex-center shrink-0">
        <svg
          className="w-5 h-5 text-[#da7756] animate-spin-slow"
          viewBox="0 0 24 24"
          fill="none"
          strokeWidth={1.5}
          stroke="currentColor"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            d="M9.813 15.904 9 18.75l-.813-2.846a4.5 4.5 0 0 0-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 0 0 3.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 0 0 3.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 0 0-3.09 3.09ZM18.259 8.715 18 9.75l-.259-1.035a3.375 3.375 0 0 0-2.455-2.456L14.25 6l1.036-.259a3.375 3.375 0 0 0 2.455-2.456L18 2.25l.259 1.035a3.375 3.375 0 0 0 2.455 2.456L21.75 6l-1.036.259a3.375 3.375 0 0 0-2.455 2.456Z"
          />
        </svg>
      </div>

      <div className="bg-surface border border-border rounded-2xl rounded-tl-md px-4 py-3 shadow-sm">
        <div className="flex items-center gap-2.5">
          <div className="flex gap-1">
            <span className="w-1.5 h-1.5 rounded-full bg-[#da7756] animate-pulse" />
            <span
              className="w-1.5 h-1.5 rounded-full bg-[#da7756] animate-pulse"
              style={{ animationDelay: "300ms" }}
            />
            <span
              className="w-1.5 h-1.5 rounded-full bg-[#da7756] animate-pulse"
              style={{ animationDelay: "600ms" }}
            />
          </div>
          <span className="text-xs font-medium text-[#da7756]">
            {KEYWORDS[index]}
          </span>
        </div>
      </div>
    </div>
  );
}
