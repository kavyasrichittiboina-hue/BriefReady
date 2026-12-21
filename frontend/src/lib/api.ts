import axios from "axios";

export const REQUEST_TIMEOUT_MS = 120_000;

const configuredApiBaseUrl = (
  import.meta.env.VITE_API_BASE_URL as string | undefined
)?.trim();
export function normalizeApiBaseUrl(value: string | undefined): string {
  if (!value) return "/api/v1";

  let normalized = value.replace(/\/+$/, "");
  normalized = normalized.replace(/\/api\/v1\/analyze$/i, "");
  normalized = normalized.replace(/\/api\/v1$/i, "");
  normalized = normalized.replace(/\/+$/, "");

  return `${normalized}/api/v1`;
}

export const API_BASE_URL = normalizeApiBaseUrl(configuredApiBaseUrl);

export const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: REQUEST_TIMEOUT_MS,
  headers: { "Content-Type": "application/json" },
});

export class ApiError extends Error {
  constructor(
    public readonly code: string,
    message: string,
    public readonly status: number | null = null,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

interface ErrorBody {
  error?: { code?: unknown; message?: unknown; details?: { msg?: unknown }[] };
}

export function toApiError(error: unknown): ApiError {
  if (error instanceof ApiError) return error;
  if (axios.isCancel(error)) return new ApiError("cancelled", "The analysis was cancelled.");
  if (!axios.isAxiosError<ErrorBody>(error)) {
    return new ApiError("unexpected_error", "Something went wrong. Try again.");
  }
  if (error.code === "ECONNABORTED" || error.code === "ETIMEDOUT") {
    return new ApiError("request_timeout", "The analysis took too long. Try again.");
  }
  if (!error.response) {
    return new ApiError("network_error", "Cannot reach BriefReady. Check your connection and try again.");
  }

  const { status, data } = error.response;
  const body = data?.error;
  if (typeof body?.code === "string" && typeof body.message === "string") {
    const detail = body.details?.[0]?.msg;
    return new ApiError(body.code, typeof detail === "string" ? detail : body.message, status);
  }
  // No backend error body: typically the dev proxy cannot reach FastAPI.
  return new ApiError(
    "backend_unavailable",
    "The analysis service is not responding. Check that the backend is running.",
    status,
  );
}
