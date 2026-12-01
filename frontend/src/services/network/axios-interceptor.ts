import environment from "@/common/environments";
import axios from "axios";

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

export default api;
