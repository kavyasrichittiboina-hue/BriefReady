import { act, renderHook } from "@testing-library/react";
import { AxiosError, CanceledError, type AxiosResponse } from "axios";
import { afterEach, describe, expect, it, vi } from "vitest";
import { useAnalysis } from "@/hooks/useAnalysis";
import { api, normalizeApiBaseUrl, toApiError } from "@/lib/api";
import { locateQuote } from "@/lib/offsets";
import { MAX_REQUEST_LENGTH, requestSchema } from "@/schemas/requestSchema";
import { analyzeRequest } from "@/services/analysisService";
import { analysisResponse } from "./fixtures/analysisResponse";

const text = analysisResponse.original_request;
const reply = (data: unknown) => ({ data }) as AxiosResponse;
const httpError = (status: number, data: unknown) =>
  new AxiosError("failed", "ERR_BAD_RESPONSE", undefined, undefined, { status, data } as AxiosResponse);

afterEach(() => vi.restoreAllMocks());

describe("request validation", () => {
  const valid = (value: string) => requestSchema.safeParse({ original_request: value }).success;

  it("matches the backend limits", () => {
    expect(valid(" \n ")).toBe(false);
    expect(valid("😀".repeat(MAX_REQUEST_LENGTH))).toBe(true);
    expect(valid("a".repeat(MAX_REQUEST_LENGTH + 1))).toBe(false);
  });
});

describe("production API URL normalization", () => {
  it("uses the exact Render API base without duplicated prefixes", () => {
    expect(normalizeApiBaseUrl("https://briefready-evcm.onrender.com"))
      .toBe("https://briefready-evcm.onrender.com/api/v1");
    expect(normalizeApiBaseUrl("https://briefready-evcm.onrender.com/"))
      .toBe("https://briefready-evcm.onrender.com/api/v1");
    expect(normalizeApiBaseUrl("https://briefready-evcm.onrender.com/api/v1"))
      .toBe("https://briefready-evcm.onrender.com/api/v1");
    expect(normalizeApiBaseUrl("https://briefready-evcm.onrender.com/api/v1/analyze"))
      .toBe("https://briefready-evcm.onrender.com/api/v1");
    expect(normalizeApiBaseUrl("  https://briefready-evcm.onrender.com/api/v1/  "))
      .toBe("https://briefready-evcm.onrender.com/api/v1");
  });

  it("uses the local Vite proxy when no environment value is configured in dev", () => {
    expect(normalizeApiBaseUrl(undefined)).toBe("/api/v1");
    expect(normalizeApiBaseUrl("   ")).toBe("/api/v1");
  });

  it("rejects missing API base URL when explicit production URL is required", () => {
    expect(() => normalizeApiBaseUrl(undefined, { requireExplicitUrl: true }))
      .toThrow(/VITE_API_BASE_URL is not configured for production/i);
    expect(() => normalizeApiBaseUrl("   ", { requireExplicitUrl: true }))
      .toThrow(/VITE_API_BASE_URL is not configured for production/i);
  });

  it("rejects Render deployment log text and malformed URLs", () => {
    expect(() =>
      normalizeApiBaseUrl(
        "==> Available at your primary URL https://briefready-evcm.onrender.com",
        { requireExplicitUrl: true },
      ),
    ).toThrow(/whitespace or deployment log text/i);
    expect(() => normalizeApiBaseUrl("briefready-evcm.onrender.com"))
      .toThrow(/must start with https:\/\/ or http:\/\//i);
    expect(() => normalizeApiBaseUrl("ftp://briefready-evcm.onrender.com"))
      .toThrow(/must start with https:\/\/ or http:\/\//i);
    expect(() => normalizeApiBaseUrl("https://briefready-evcm.onrender.com?foo=bar"))
      .toThrow(/must not include credentials, query parameters, or URL fragments/i);
  });
});

describe("evidence offsets", () => {
  it("locates exact quotes after characters outside the BMP", () => {
    const { evidence } = analysisResponse.confirmed_requirements[0]!;
    const range = locateQuote(text, evidence.source_quote, evidence.start_offset, evidence.end_offset);
    expect(range).not.toBeNull();
    expect(text.slice(range!.start, range!.end)).toBe("Customers can export PDF invoices");
  });

  it("rejects a range that does not reproduce the quote", () => {
    expect(locateQuote(text, "Customers", 0, 9)).toBeNull();
    expect(locateQuote(text, null, null, null)).toBeNull();
  });
});

describe("analysis service", () => {
  it("sends the text untouched", async () => {
    const post = vi.spyOn(api, "post").mockResolvedValue(reply(analysisResponse));
    await expect(analyzeRequest(text)).resolves.toBe(analysisResponse);
    expect(post).toHaveBeenCalledWith("/analyze", { original_request: text }, { signal: undefined });
  });

  it("rejects a response whose original request differs", async () => {
    vi.spyOn(api, "post").mockResolvedValue(reply(analysisResponse));
    await expect(analyzeRequest(`${text} `)).rejects.toMatchObject({ code: "invalid_response" });
  });

  it("keeps backend error codes and recognises an unreachable backend", () => {
    const body = { error: { code: "gemini_rate_limited", message: "Quota exceeded." } };
    expect(toApiError(httpError(429, body))).toMatchObject({ code: "gemini_rate_limited", status: 429 });
    expect(toApiError(httpError(500, ""))).toMatchObject({ code: "backend_unavailable" });
    expect(toApiError(new AxiosError("t", "ECONNABORTED"))).toMatchObject({ code: "request_timeout" });
    expect(toApiError(new CanceledError())).toMatchObject({ code: "cancelled" });
  });
});

describe("useAnalysis", () => {
  it("returns to idle when an in-flight analysis is cancelled", async () => {
    let finish!: (value: AxiosResponse) => void;
    vi.spyOn(api, "post").mockReturnValue(new Promise((resolve) => (finish = resolve)));
    const { result } = renderHook(() => useAnalysis());

    act(() => void result.current.analyze(text));
    expect(result.current.status).toBe("loading");

    act(() => result.current.cancel());
    expect(result.current.status).toBe("idle");

    await act(async () => {
      finish(reply(analysisResponse));
      await Promise.resolve();
    });
    expect(result.current.status).toBe("idle");
  });

  it("moves to success, then resets", async () => {
    vi.spyOn(api, "post").mockResolvedValue(reply(analysisResponse));
    const { result } = renderHook(() => useAnalysis());
    await act(() => result.current.analyze(text));
    expect(result.current.status).toBe("success");
    act(() => result.current.reset());
    expect(result.current.status).toBe("idle");
  });

  it("exposes failures without inventing data", async () => {
    vi.spyOn(api, "post").mockRejectedValue(httpError(504, { error: { code: "gemini_timeout", message: "Timed out." } }));
    const { result } = renderHook(() => useAnalysis());
    await act(() => result.current.analyze(text));
    expect(result.current).toMatchObject({ status: "error", data: null, error: { code: "gemini_timeout" } });
  });

  it("ignores a response that arrives after a reset", async () => {
    let finish!: (value: AxiosResponse) => void;
    vi.spyOn(api, "post").mockReturnValue(new Promise((resolve) => (finish = resolve)));
    const { result } = renderHook(() => useAnalysis());
    let pending!: Promise<unknown>;
    act(() => void (pending = result.current.analyze(text)));
    act(() => result.current.reset());
    await act(async () => {
      finish(reply(analysisResponse));
      await pending;
    });
    expect(result.current.status).toBe("idle");
  });
});
