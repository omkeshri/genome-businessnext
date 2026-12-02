import type { GetServerSideProps } from "next";
import Head from "next/head";
import ChatContainer from "@/modules/chat/containers/chat.container";
import CustomerService, {
  type Customer,
} from "@/services/customer/customer.service";

interface ChatPageProps {
  customers: Customer[];
}

const customerService = new CustomerService();

export const getServerSideProps: GetServerSideProps<ChatPageProps> = async ({
  req,
}) => {
  const customers = await customerService.getCustomersSsr(req);
  return { props: { customers } };
};

export default function ChatPage({ customers }: ChatPageProps) {
  return (
    <>
      <Head>
        <title>Chat — GENOME Service Agent</title>
        <meta
          name="description"
          content="Grounded banking service agent for card queries"
        />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
      </Head>
      <ChatContainer initialCustomers={customers} />
    </>
  );
}
