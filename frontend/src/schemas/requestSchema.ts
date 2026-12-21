import { z } from "zod";

export const MAX_REQUEST_LENGTH = 20_000;

/** Counts code points, as Python's len() does. */
export const requestLength = (value: string): number => Array.from(value).length;

/** Validates only. The text is never trimmed or rewritten. */
export const requestSchema = z.object({
  original_request: z
    .string()
    .refine((value) => value.trim().length > 0, "Enter a project request.")
    .refine(
      (value) => requestLength(value) <= MAX_REQUEST_LENGTH,
      `Keep the request to ${MAX_REQUEST_LENGTH.toLocaleString("en-US")} characters or fewer.`,
    ),
});

export type RequestFormValues = z.infer<typeof requestSchema>;
