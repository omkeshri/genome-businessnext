import { createContext, useCallback, useState, type ReactNode } from "react";
import chatService, {
  type AgentResponse,
  type Customer,
} from "@/services/chat/chat.service";

export interface ChatMessage {
  id: string;
  role: "user" | "agent";
  content: string;
  timestamp: Date;
  response?: AgentResponse;
}

interface ChatContextValue {
  messages: ChatMessage[];
  isLoading: boolean;
  error: string | null;
  selectedCustomer: Customer | null;
  customers: Customer[];
  setSelectedCustomer: (customer: Customer | null) => void;
  setCustomers: (customers: Customer[]) => void;
  sendMessage: (content: string) => Promise<void>;
  clearMessages: () => void;
}

export const ChatContext = createContext<ChatContextValue | null>(null);

export function ChatProvider({ children }: { children: ReactNode }) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedCustomer, setSelectedCustomer] = useState<Customer | null>(
    null,
  );
  const [customers, setCustomers] = useState<Customer[]>([]);

  const sendMessage = useCallback(
    async (content: string) => {
      if (!selectedCustomer) {
        setError("Please select a customer first.");
        return;
      }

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

  const clearMessages = useCallback(() => {
    setMessages([]);
    setError(null);
  }, []);

  return (
    <ChatContext.Provider
      value={{
        messages,
        isLoading,
        error,
        selectedCustomer,
        customers,
        setSelectedCustomer,
        setCustomers,
        sendMessage,
        clearMessages,
      }}
    >
      {children}
    </ChatContext.Provider>
  );
}
