import type { ChatMessage } from "../containers/chat.container";
import CitationBadge from "./citation-badge";

interface MessageBubbleProps {
  message: ChatMessage;
}

const responseTypeConfig = {
  answer: {
    borderColor: "border-success/30",
    bgAccent: "bg-success/5",
    label: "Answer",
    labelColor: "text-success bg-success/10 border-success/20",
  },
  decline_with_reason: {
    borderColor: "border-warning/30",
    bgAccent: "bg-warning/5",
    label: "Declined",
    labelColor: "text-warning bg-warning/10 border-warning/20",
  },
  raise_request: {
    borderColor: "border-info/30",
    bgAccent: "bg-info/5",
    label: "Service Request",
    labelColor: "text-info bg-info/10 border-info/20",
  },
  refuse: {
    borderColor: "border-danger/30",
    bgAccent: "bg-danger/5",
    label: "Cannot Assist",
    labelColor: "text-danger bg-danger/10 border-danger/20",
  },
} as const;

export default function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === "user";
  const response = message.response;
  const config = response ? responseTypeConfig[response.response_type] : null;

  if (isUser) {
    return (
      <div className="flex justify-end animate-slide-up">
        <div className="max-w-[75%] bg-primary text-primary-foreground rounded-2xl rounded-tr-sm px-4 py-3 shadow-xs">
          <p className="text-sm leading-relaxed">{message.content}</p>
          <span className="block mt-1 text-xs opacity-70">
            {message.timestamp.toLocaleTimeString([], {
              hour: "2-digit",
              minute: "2-digit",
            })}
          </span>
        </div>
      </div>
    );
  }

  return (
    <div className="flex items-start gap-3 animate-slide-up">
      <div className="w-8 h-8 rounded-full bg-primary/10 flex-center shrink-0">
        <svg
          className="w-4 h-4 text-primary"
          fill="none"
          viewBox="0 0 24 24"
          strokeWidth={2}
          stroke="currentColor"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            d="M9.813 15.904 9 18.75l-.813-2.846a4.5 4.5 0 0 0-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 0 0 3.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 0 0 3.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 0 0-3.09 3.09ZM18.259 8.715 18 9.75l-.259-1.035a3.375 3.375 0 0 0-2.455-2.456L14.25 6l1.036-.259a3.375 3.375 0 0 0 2.455-2.456L18 2.25l.259 1.035a3.375 3.375 0 0 0 2.455 2.456L21.75 6l-1.036.259a3.375 3.375 0 0 0-2.455 2.456Z"
          />
        </svg>
      </div>

      <div className={`max-w-[75%] bg-surface border ${config?.borderColor ?? "border-border"} rounded-2xl rounded-tl-sm shadow-xs overflow-hidden`}>
        {config && (
          <div className={`flex items-center gap-2 px-4 pt-3 pb-0`}>
            <span
              className={`inline-flex px-2 py-0.5 text-xs font-medium rounded-full border ${config.labelColor}`}
            >
              {config.label}
            </span>
          </div>
        )}

        <div className="px-4 py-3">
          <p className="text-sm leading-relaxed text-surface-foreground whitespace-pre-wrap">
            {message.content}
          </p>

          {response?.service_request && (
            <div className="mt-3 p-3 bg-info/5 border border-info/20 rounded-lg">
              <p className="text-xs font-medium text-info mb-1">
                Service Request Created
              </p>
              <div className="text-xs text-muted-foreground space-y-0.5">
                <p>ID: {response.service_request.sr_id}</p>
                <p>Queue: {response.service_request.category}</p>
                <p>SLA: {response.service_request.sla_hours} hours</p>
                {response.service_request.summary && (
                  <p>Summary: {response.service_request.summary}</p>
                )}
              </div>
            </div>
          )}

          {response?.citations && response.citations.length > 0 && (
            <div className="mt-3 flex flex-wrap gap-1.5">
              {response.citations.map((citation, idx) => (
                <CitationBadge
                  key={idx}
                  documentId={citation.document_id}
                  section={citation.section}
                  quote={citation.quote}
                />
              ))}
            </div>
          )}

          <span className="block mt-2 text-xs text-muted-foreground">
            {message.timestamp.toLocaleTimeString([], {
              hour: "2-digit",
              minute: "2-digit",
            })}
          </span>
        </div>
      </div>
    </div>
  );
}
