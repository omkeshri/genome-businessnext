import { useEffect, useRef } from "react";
import type { ChatMessage } from "../containers/chat.container";
import MessageBubble from "./message-bubble";
import TypingIndicator from "./typing-indicator";

interface MessageListProps {
  messages: ChatMessage[];
  isLoading: boolean;
}

export default function MessageList({ messages, isLoading }: MessageListProps) {
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  if (messages.length === 0 && !isLoading) {
    return (
      <div className="flex-1 flex-center">
        <div className="text-center px-6">
          <div className="w-20 h-20 rounded-2xl bg-gradient-to-br from-[#da7756]/15 to-[#da7756]/5 flex-center mx-auto mb-5">
            <svg
              className="w-10 h-10 text-[#da7756]"
              fill="none"
              viewBox="0 0 24 24"
              strokeWidth={1}
              stroke="currentColor"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                d="M9.813 15.904 9 18.75l-.813-2.846a4.5 4.5 0 0 0-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 0 0 3.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 0 0 3.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 0 0-3.09 3.09ZM18.259 8.715 18 9.75l-.259-1.035a3.375 3.375 0 0 0-2.455-2.456L14.25 6l1.036-.259a3.375 3.375 0 0 0 2.455-2.456L18 2.25l.259 1.035a3.375 3.375 0 0 0 2.455 2.456L21.75 6l-1.036.259a3.375 3.375 0 0 0-2.455 2.456Z"
              />
            </svg>
          </div>
          <h3 className="text-lg font-semibold text-foreground mb-1.5">
            How can I help you today?
          </h3>
          <p className="text-sm text-muted-foreground max-w-sm leading-relaxed">
            Select a customer above, then ask about their credit card — fees, limits, disputes, or service requests.
          </p>
          <div className="mt-6 flex flex-wrap justify-center gap-2">
            {["What is my annual fee?", "Can I increase my limit?", "I want to dispute a charge"].map(
              (suggestion) => (
                <span
                  key={suggestion}
                  className="inline-block px-3 py-1.5 text-xs text-muted-foreground bg-muted rounded-lg border border-border"
                >
                  {suggestion}
                </span>
              ),
            )}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 overflow-y-auto px-4 py-6 space-y-5 scrollbar-none">
      {messages.map((msg) => (
        <MessageBubble key={msg.id} message={msg} />
      ))}
      {isLoading && <TypingIndicator />}
      <div ref={bottomRef} />
    </div>
  );
}
