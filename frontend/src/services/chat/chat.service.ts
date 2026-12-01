import api from "@/services/network/axios-interceptor";

interface Citation {
  document_id: string;
  section: string | null;
  quote: string | null;
}

interface ServiceRequest {
  request_id: string;
  queue: string;
  sla_hours: number;
}

export interface AgentResponse {
  response_type: "answer" | "decline_with_reason" | "raise_request" | "refuse";
  message: string;
  citations: Citation[];
  service_request: ServiceRequest | null;
  decline_reason_code: string | null;
  routing_suggested: string | null;
}

export interface Customer {
  customer_id: string;
  name: string;
  card_product: string;
}

interface ChatRequest {
  customer_id: string;
  message: string;
}

class ChatService {
  async sendMessage(payload: ChatRequest): Promise<AgentResponse> {
    const { data } = await api.post<AgentResponse>("/chat", payload);
    return data;
  }

  async getCustomers(): Promise<Customer[]> {
    const { data } = await api.get<Customer[]>("/customers");
    return data;
  }
}

const chatService = new ChatService();
export default chatService;
