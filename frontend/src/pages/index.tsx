import Head from "next/head";
import ChatContainer from "@/modules/chat/containers/chat.container";

export default function Home() {
  return (
    <>
      <Head>
        <title>GENOME Service Agent</title>
        <meta
          name="description"
          content="Grounded banking service agent for card queries"
        />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
      </Head>
      <ChatContainer />
    </>
  );
}
