import axios from "axios";

export const REQUEST_TIMEOUT_MS = 120_000;

export interface NormalizeApiBaseUrlOptions {
  /** Require an explicit absolute http(s) origin instead of falling back to /api/v1. */
  requireExplicitUrl?: boolean;
}

const API_BASE_SUFFIX_RE = /\/api\/v1(?:\/analyze)?$/i;

function normalizePathname(pathname: string): string {
  const withoutTrailingSlash = pathname.replace(/\/+$/, "");
  const withoutApiSuffix = withoutTrailingSlash.replace(API_BASE_SUFFIX_RE, "");
  return withoutApiSuffix.replace(/\/+$/, "");
}

export function normalizeApiBaseUrl(
  value: string | undefined,
  options: NormalizeApiBaseUrlOptions = {},
): string {
  const trimmed = value?.trim() ?? "";

  if (!trimmed) {
    if (options.requireExplicitUrl) {
      throw new Error(
        "VITE_API_BASE_URL is not configured for production. " +
          "Set it in Vercel to the backend origin (for example: https://briefready-evcm.onrender.com).",
      );
    }
    return "/api/v1";
  }

  if (/\s/.test(trimmed) || trimmed.includes("==>")) {
    throw new Error(
      "VITE_API_BASE_URL is malformed and contains whitespace or deployment log text. " +
        "Set only the backend URL (for example: https://briefready-evcm.onrender.com).",
    );
  }

  if (!/^https?:\/\//i.test(trimmed)) {
    throw new Error(
      "VITE_API_BASE_URL must start with https:// or http://. " +
        "Set only the backend URL (for example: https://briefready-evcm.onrender.com).",
    );
  }

  let parsed: URL;
  try {
    parsed = new URL(trimmed);
  } catch {
    throw new Error(
      "VITE_API_BASE_URL is not a valid URL. " +
        "Set only the backend URL (for example: https://briefready-evcm.onrender.com).",
    );
  }

  if (!parsed.hostname || (parsed.protocol !== "https:" && parsed.protocol !== "http:")) {
    throw new Error(
      "VITE_API_BASE_URL must be a valid http(s) URL with a hostname. " +
        "Set only the backend URL (for example: https://briefready-evcm.onrender.com).",
    );
  }

  if (parsed.username || parsed.password || parsed.search || parsed.hash) {
    throw new Error(
      "VITE_API_BASE_URL must not include credentials, query parameters, or URL fragments.",
    );
  }

  const basePath = normalizePathname(parsed.pathname);
  return `${parsed.origin}${basePath}/api/v1`;
}

function resolveConfiguredApiBaseUrl(): {
  baseUrl: string;
  configError: string | null;
} {
  const configured = import.meta.env.VITE_API_BASE_URL as string | undefined;
  try {
    return {
      baseUrl: normalizeApiBaseUrl(configured, {
        requireExplicitUrl: import.meta.env.PROD,
      }),
      configError: null,
    };
  } catch (error) {
    return {
      baseUrl: "",
      configError:
        error instanceof Error
          ? error.message
          : "VITE_API_BASE_URL is missing or invalid.",
    };
  }
}

const resolvedApiConfig = resolveConfiguredApiBaseUrl();

export const API_BASE_URL = resolvedApiConfig.baseUrl;
export const API_CONFIG_ERROR = resolvedApiConfig.configError;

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

export const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: REQUEST_TIMEOUT_MS,
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  if (API_CONFIG_ERROR) {
    return Promise.reject(new ApiError("configuration_error", API_CONFIG_ERROR));
  }
  return config;
});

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
