import { useCallback, useEffect, useRef, useState } from "react";
import { toApiError, type ApiError } from "@/lib/api";
import { analyzeRequest } from "@/services/analysisService";
import type { AnalysisResponse } from "@/types/analysis";

export type AnalysisState =
  | { status: "idle"; data: null; error: null }
  | { status: "loading"; data: null; error: null }
  | { status: "success"; data: AnalysisResponse; error: null }
  | { status: "error"; data: null; error: ApiError };

const IDLE: AnalysisState = { status: "idle", data: null, error: null };

/** State lives in memory only; nothing is stored on a server or in the browser. */
export function useAnalysis() {
  const [state, setState] = useState<AnalysisState>(IDLE);
  const current = useRef<AbortController | null>(null);

  const cancel = useCallback(() => {
    current.current?.abort();
    current.current = null;
    setState(IDLE);
  }, []);

  useEffect(() => cancel, [cancel]);

  const analyze = useCallback(
    async (originalRequest: string): Promise<AnalysisResponse | null> => {
      cancel();
      const controller = new AbortController();
      current.current = controller;
      setState({ status: "loading", data: null, error: null });
      try {
        const data = await analyzeRequest(originalRequest, { signal: controller.signal });
        if (current.current !== controller) return null;
        setState({ status: "success", data, error: null });
        return data;
      } catch (error) {
        if (current.current !== controller) return null;
        setState({ status: "error", data: null, error: toApiError(error) });
        return null;
      }
    },
    [cancel],
  );

  const reset = useCallback(() => {
    cancel();
    setState(IDLE);
  }, [cancel]);

  return { ...state, analyze, reset, cancel };
}
