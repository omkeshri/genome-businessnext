import type { IncomingMessage } from "http";
import api from "@/services/network/axios-interceptor";
import { createSSRApi } from "@/services/network/axios-interceptor";

export interface Customer {
  customer_id: string;
  name: string;
  card_product: string;
}

export default class CustomerService {
  async getCustomers(): Promise<Customer[]> {
    const { data } = await api.get<Customer[]>("/customers");
    return data;
  }

  async getCustomersSsr(req?: IncomingMessage): Promise<Customer[]> {
    try {
      const ssrApi = createSSRApi(req);
      const { data } = await ssrApi.get<Customer[]>("/customers");
      return data;
    } catch {
      return [];
    }
  }
}
