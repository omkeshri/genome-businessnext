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
    icon: (
      <path strokeLinecap="round" strokeLinejoin="round" d="M9 12.75 11.25 15 15 9.75M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0Z" />
    ),
  },
  decline_with_reason: {
    borderColor: "border-warning/30",
    bgAccent: "bg-warning/5",
    label: "Declined",
    labelColor: "text-warning bg-warning/10 border-warning/20",
    icon: (
      <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v3.75m-9.303 3.376c-.866 1.5.217 3.374 1.948 3.374h14.71c1.73 0 2.813-1.874 1.948-3.374L13.949 3.378c-.866-1.5-3.032-1.5-3.898 0L2.697 16.126ZM12 15.75h.007v.008H12v-.008Z" />
    ),
  },
  raise_request: {
    borderColor: "border-info/30",
    bgAccent: "bg-info/5",
    label: "Service Request",
    labelColor: "text-info bg-info/10 border-info/20",
    icon: (
      <path strokeLinecap="round" strokeLinejoin="round" d="M15.75 6a3.75 3.75 0 1 1-7.5 0 3.75 3.75 0 0 1 7.5 0ZM4.501 20.118a7.5 7.5 0 0 1 14.998 0A17.933 17.933 0 0 1 12 21.75c-2.676 0-5.216-.584-7.499-1.632Z" />
    ),
  },
  refuse: {
    borderColor: "border-danger/30",
    bgAccent: "bg-danger/5",
    label: "Cannot Assist",
    labelColor: "text-danger bg-danger/10 border-danger/20",
    icon: (
      <path strokeLinecap="round" strokeLinejoin="round" d="M18.364 18.364A9 9 0 0 0 5.636 5.636m12.728 12.728A9 9 0 0 1 5.636 5.636m12.728 12.728L5.636 5.636" />
    ),
  },
} as const;

export default function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === "user";
  const response = message.response;
  const config = response ? responseTypeConfig[response.response_type] : null;

  if (isUser) {
    return (
      <div className="flex justify-end animate-slide-up">
        <div className="max-w-[75%] bg-primary text-primary-foreground rounded-2xl rounded-tr-sm px-4 py-3 shadow-sm">
          <p className="text-sm leading-relaxed">{message.content}</p>
          <span className="block mt-1.5 text-[11px] opacity-60">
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
      <div className="w-9 h-9 rounded-xl bg-[#da7756]/10 flex-center shrink-0">
        <svg
          className="w-5 h-5 text-[#da7756]"
          fill="none"
          viewBox="0 0 24 24"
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

      <div className={`max-w-[75%] bg-surface border ${config?.borderColor ?? "border-border"} rounded-2xl rounded-tl-md shadow-sm`}>
        {config && (
          <div className="flex items-center gap-2 px-4 pt-3">
            <span
              className={`inline-flex items-center gap-1 px-2 py-0.5 text-[11px] font-medium rounded-full border ${config.labelColor}`}
            >
              <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" strokeWidth={2} stroke="currentColor">
                {config.icon}
              </svg>
              {config.label}
            </span>
          </div>
        )}

        <div className="px-4 py-3">
          <p className="text-sm leading-relaxed text-surface-foreground whitespace-pre-wrap">
            {message.content}
          </p>

          {response?.service_request && (
            <div className="mt-3 p-3 bg-info/5 border border-info/20 rounded-xl">
              <div className="flex items-center gap-1.5 mb-2">
                <svg className="w-3.5 h-3.5 text-info" fill="none" viewBox="0 0 24 24" strokeWidth={2} stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" d="M9 12h3.75M9 15h3.75M9 18h3.75m3 .75H18a2.25 2.25 0 0 0 2.25-2.25V6.108c0-1.135-.845-2.098-1.976-2.192a48.424 48.424 0 0 0-1.123-.08m-5.801 0c-.065.21-.1.433-.1.664 0 .414.336.75.75.75h4.5a.75.75 0 0 0 .75-.75 2.25 2.25 0 0 0-.1-.664m-5.8 0A2.251 2.251 0 0 1 13.5 2.25H15c1.012 0 1.867.668 2.15 1.586m-5.8 0c-.376.023-.75.05-1.124.08C9.095 4.01 8.25 4.973 8.25 6.108V8.25m0 0H4.875c-.621 0-1.125.504-1.125 1.125v11.25c0 .621.504 1.125 1.125 1.125h9.75c.621 0 1.125-.504 1.125-1.125V9.375c0-.621-.504-1.125-1.125-1.125H8.25Z" />
                </svg>
                <p className="text-xs font-semibold text-info">Service Request Created</p>
              </div>
              <div className="text-xs text-muted-foreground space-y-1 pl-5">
                <p><span className="text-surface-foreground font-medium">ID:</span> {response.service_request.sr_id}</p>
                <p><span className="text-surface-foreground font-medium">Queue:</span> {response.service_request.category}</p>
                <p><span className="text-surface-foreground font-medium">SLA:</span> {response.service_request.sla_hours} hours</p>
                {response.service_request.summary && (
                  <p><span className="text-surface-foreground font-medium">Summary:</span> {response.service_request.summary}</p>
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

          <span className="block mt-2 text-[11px] text-muted-foreground">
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
