import { useState, useCallback } from "react";
import ChatService, { type AgentResponse } from "@/services/chat/chat.service";
import type { Customer } from "@/services/customer/customer.service";
import CustomerSelector from "../components/customer-selector";
import MessageList from "../components/message-list";
import ChatInput from "../components/chat-input";

const chatService = new ChatService();

export interface ChatMessage {
  id: string;
  role: "user" | "agent";
  content: string;
  timestamp: Date;
  response?: AgentResponse;
}

interface ChatContainerProps {
  initialCustomers: Customer[];
}

export default function ChatContainer({ initialCustomers }: ChatContainerProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedCustomer, setSelectedCustomer] = useState<Customer | null>(null);

  const sendMessage = useCallback(
    async (content: string) => {
      if (!selectedCustomer) return;

      const userMessage: ChatMessage = {
        id: crypto.randomUUID(),
        role: "user",
        content,
        timestamp: new Date(),
      };

      setMessages((prev) => [...prev, userMessage]);
      setIsLoading(true);
      setError(null);

      try {
        const response = await chatService.sendMessage({
          customer_id: selectedCustomer.customer_id,
          message: content,
        });

        const agentMessage: ChatMessage = {
          id: crypto.randomUUID(),
          role: "agent",
          content: response.message,
          timestamp: new Date(),
          response,
        };

        setMessages((prev) => [...prev, agentMessage]);
      } catch {
        setError("Failed to get a response. Please try again.");
      } finally {
        setIsLoading(false);
      }
    },
    [selectedCustomer],
  );

  const handleSelectCustomer = useCallback(
    (customer: Customer | null) => {
      setSelectedCustomer(customer);
      setMessages([]);
      setError(null);
    },
    [],
  );

  return (
    <div className="flex flex-col h-screen bg-background">
      <header className="flex items-center gap-3 px-4 h-14 border-b border-border bg-surface shrink-0">
        <div className="w-8 h-8 rounded-lg bg-primary flex-center">
          <svg
            className="w-5 h-5 text-primary-foreground"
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
        <div>
          <h1 className="text-sm font-semibold text-foreground">
            GENOME Service Agent
          </h1>
          <p className="text-xs text-muted-foreground">
            Grounded banking query assistant
          </p>
        </div>
      </header>

      <CustomerSelector
        customers={initialCustomers}
        selectedCustomer={selectedCustomer}
        onSelect={handleSelectCustomer}
        onClear={() => { setMessages([]); setError(null); }}
      />

      {error && (
        <div className="mx-4 mt-3 px-4 py-2 bg-danger/10 border border-danger/20 rounded-lg text-sm text-danger">
          {error}
        </div>
      )}

      <MessageList messages={messages} isLoading={isLoading} />

      <ChatInput onSend={sendMessage} isDisabled={isLoading || !selectedCustomer} />
    </div>
  );
}
