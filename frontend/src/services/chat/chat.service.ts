import api from "@/services/network/axios-interceptor";

interface Citation {
  document_id: string;
  section: string | null;
  quote: string | null;
}

interface ServiceRequest {
  sr_id: string;
  category: string;
  sla_hours: number;
  summary: string;
}

export interface AgentResponse {
  response_type: "answer" | "decline_with_reason" | "raise_request" | "refuse";
  message: string;
  citations: Citation[];
  service_request: ServiceRequest | null;
  decline_reason_code: string | null;
  routing_suggested: string | null;
}

interface ChatRequest {
  customer_id: string;
  message: string;
}

export default class ChatService {
  async sendMessage(payload: ChatRequest): Promise<AgentResponse> {
    const { data } = await api.post<AgentResponse>("/chat", payload);
    return data;
  }
}
