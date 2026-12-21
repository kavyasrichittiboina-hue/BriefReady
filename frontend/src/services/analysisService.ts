import { api, ApiError, toApiError } from "@/lib/api";
import { requestSchema } from "@/schemas/requestSchema";
import type { AnalysisRequest, AnalysisResponse } from "@/types/analysis";

function isAnalysisResponse(data: unknown, sent: string): data is AnalysisResponse {
  if (typeof data !== "object" || data === null) return false;
  const response = data as Partial<AnalysisResponse>;
  return (
    response.original_request === sent &&
    Array.isArray(response.confirmed_requirements) &&
    Array.isArray(response.unclear_requirements) &&
    Array.isArray(response.vague_wording) &&
    Array.isArray(response.missing_information) &&
    Array.isArray(response.clarification_questions) &&
    typeof response.project_brief === "object" &&
    response.project_brief !== null
  );
}

export async function analyzeRequest(
  originalRequest: string,
  options: { signal?: AbortSignal } = {},
): Promise<AnalysisResponse> {
  const parsed = requestSchema.safeParse({ original_request: originalRequest });
  if (!parsed.success) {
    throw new ApiError("validation_error", parsed.error.issues[0]?.message ?? "Invalid request.");
  }

  const payload: AnalysisRequest = { original_request: originalRequest };
  let data: unknown;
  try {
    ({ data } = await api.post<unknown>("/analyze", payload, { signal: options.signal }));
  } catch (error) {
    throw toApiError(error);
  }

  if (!isAnalysisResponse(data, originalRequest)) {
    throw new ApiError("invalid_response", "The service returned an unexpected response.");
  }
  return data;
}
