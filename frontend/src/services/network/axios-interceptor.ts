import environment from "@/common/environments";
import axios, { type AxiosInstance } from "axios";
import type { IncomingMessage } from "http";

const api = axios.create({
  baseURL: environment.API_BASE_URL + "/api",
  headers: {
    "Content-Type": "application/json",
    accept: "*/*",
  },
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const res = error.response;
    return Promise.reject(res);
  },
);

export function createSSRApi(req?: IncomingMessage): AxiosInstance {
  const ssrApi = axios.create({
    baseURL: environment.API_BASE_URL + "/api",
    headers: {
      "Content-Type": "application/json",
      accept: "*/*",
      ...(req?.headers?.cookie ? { cookie: req.headers.cookie } : {}),
    },
  });

  ssrApi.interceptors.response.use(
    (response) => response,
    (error) => {
      const res = error.response;
      return Promise.reject(res);
    },
  );

  return ssrApi;
}

export default api;
