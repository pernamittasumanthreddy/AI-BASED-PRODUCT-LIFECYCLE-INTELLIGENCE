import axios from "axios";

export const api = axios.create({
  baseURL: "/api",
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("pli_access_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

let isRefreshing = false;
let pendingQueue: Array<(token: string | null) => void> = [];

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;
    if (error.response?.status === 401 && !original._retry && !original.url?.includes("/auth/login")) {
      const refresh = localStorage.getItem("pli_refresh_token");
      if (!refresh) {
        return Promise.reject(error);
      }
      if (isRefreshing) {
        return new Promise((resolve, reject) => {
          pendingQueue.push((newToken) => {
            if (newToken) {
              original.headers.Authorization = `Bearer ${newToken}`;
              resolve(api(original));
            } else {
              reject(error);
            }
          });
        });
      }
      original._retry = true;
      isRefreshing = true;
      try {
        const res = await axios.post("/api/auth/refresh/", { refresh });
        const newAccess = res.data.access;
        localStorage.setItem("pli_access_token", newAccess);
        if (res.data.refresh) {
          localStorage.setItem("pli_refresh_token", res.data.refresh);
        }
        pendingQueue.forEach((cb) => cb(newAccess));
        pendingQueue = [];
        original.headers.Authorization = `Bearer ${newAccess}`;
        return api(original);
      } catch {
        localStorage.removeItem("pli_access_token");
        localStorage.removeItem("pli_refresh_token");
        pendingQueue.forEach((cb) => cb(null));
        pendingQueue = [];
        return Promise.reject(error);
      } finally {
        isRefreshing = false;
      }
    }
    return Promise.reject(error);
  }
);

export function formatCurrency(val: number | string | null | undefined): string {
  const num = Number(val ?? 0);
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: num >= 100 ? 0 : 2,
  }).format(num);
}

export function extractErrorMessage(err: unknown): string {
  if (axios.isAxiosError(err)) {
    const data = err.response?.data;
    if (typeof data?.detail === "string") return data.detail;
    if (data?.detail && typeof data.detail === "object") {
      const firstKey = Object.keys(data.detail)[0];
      const val = data.detail[firstKey];
      return `${firstKey}: ${Array.isArray(val) ? val[0] : String(val)}`;
    }
    if (typeof data?.error === "string") return data.error;
    return err.message;
  }
  return "An unexpected error occurred.";
}
