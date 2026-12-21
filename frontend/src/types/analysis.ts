/**
 * Mirrors backend/app/schemas. Pydantic serialises every field, so nullable
 * fields are `T | null` rather than optional. Offsets count Unicode code points:
 * convert them with lib/offsets before slicing a JavaScript string.
 */
export type RequirementCategory =
  | "functional"
  | "non_functional"
  | "technical"
  | "business"
  | "constraint"
  | "other";

export type RequirementClassification = "CONFIRMED" | "UNCLEAR";

export type EvidenceIssueCode =
  | "missing_evidence"
  | "whitespace_only_evidence"
  | "quote_not_found"
  | "unsupported_details"
  | "ambiguous_or_incomplete"
  | "insufficient_evidence"
  | "duplicate_requirement_id";

export type VagueFindingCategory =
  | "quality"
  | "usability"
  | "performance"
  | "security"
  | "scalability"
  | "design"
  | "experience"
  | "unclear_requirement";

export type MissingInformationCategory =
  | "target_users"
  | "project_scope"
  | "required_features"
  | "authentication"
  | "payment_gateway"
  | "integrations"
  | "performance"
  | "security"
  | "platform"
  | "data_storage"
  | "delivery_timeline"
  | "budget"
  | "acceptance_criteria"
  | "other";

export type ClarificationPriority = "HIGH" | "MEDIUM" | "LOW";
export type ReadinessLevel = "ready" | "partially_ready" | "not_ready";

interface SourceOffsets {
  start_offset: number | null;
  end_offset: number | null;
}

export interface ExtractedRequirement {
  id: string;
  description: string;
  category: RequirementCategory;
  evidence_quote: string | null;
  notes: string | null;
}

export interface RequirementExtractionResult {
  original_request: string;
  requirements: ExtractedRequirement[];
  insufficient_input: boolean;
  extraction_note: string | null;
}

export interface EvidenceSpan {
  start: number;
  end: number;
  quote: string;
  occurrence_index: number;
}

export interface EvidenceVerification extends SourceOffsets {
  is_exact_match: boolean;
  match_status: "matched" | "empty" | "whitespace_only" | "not_found";
  source_quote: string | null;
  occurrence_count: number;
  all_occurrences: EvidenceSpan[];
  reason: string;
}

export interface EvidenceIssue {
  code: EvidenceIssueCode;
  message: string;
  detail: string | null;
}

export interface ValidatedRequirement {
  id: string;
  original_id: string | null;
  description: string;
  category: RequirementCategory;
  classification: RequirementClassification;
  classification_reason: string;
  evidence: EvidenceVerification;
  issues: EvidenceIssue[];
  unsupported_assumptions: string[];
  notes: string | null;
}

export interface MissingDecision extends SourceOffsets {
  id: string;
  description: string;
  reason: string;
  related_requirement_id: string | null;
  category: string;
  clarification_question: string | null;
  source_phrase: string | null;
}

export interface EvidenceValidationResult {
  original_request: string;
  validated_requirements: ValidatedRequirement[];
  missing_decisions: MissingDecision[];
  confirmed_count: number;
  unclear_count: number;
  invalid_evidence_count: number;
  duplicate_id_warnings: string[];
}

export interface VagueWordingFinding extends SourceOffsets {
  id: string;
  category: VagueFindingCategory;
  source_phrase: string;
  description: string;
  reason: string;
  clarification_question: string;
}

export interface MissingInformationFinding extends SourceOffsets {
  id: string;
  category: MissingInformationCategory;
  description: string;
  reason: string;
  clarification_question: string;
  related_requirement_id: string | null;
  source_phrase: string | null;
}

export interface ClarificationQuestion extends SourceOffsets {
  id: string;
  question: string;
  priority: ClarificationPriority;
  category: string;
  reason: string;
  related_requirement_ids: string[];
  related_finding_ids: string[];
  source_phrase: string | null;
  missing_information: boolean;
}

export interface BriefRequirement extends SourceOffsets {
  id: string;
  description: string;
  category: string;
  source_phrase: string;
}

export interface BriefUnclearRequirement extends SourceOffsets {
  id: string;
  description: string;
  classification_reason: string;
  source_phrase: string | null;
}

export interface BriefMissingInformation {
  id: string;
  category: string;
  description: string;
  reason: string;
  clarification_question: string | null;
  related_requirement_id: string | null;
}

export interface BriefVagueWording extends SourceOffsets {
  id: string;
  source_phrase: string;
  category: string;
  explanation: string;
  clarification_question: string;
}

export interface ReadinessSummary {
  level: ReadinessLevel;
  understood_summary: string;
  unresolved_summary: string;
  assessment: string;
  confirmed_requirement_count: number;
  unclear_requirement_count: number;
  missing_information_count: number;
  high_priority_question_count: number;
}

export interface ProjectBrief {
  project_title: string;
  project_summary: string;
  original_request: string;
  objectives: string[];
  target_users: string[];
  target_users_status: string;
  confirmed_requirements: BriefRequirement[];
  unclear_requirements: BriefUnclearRequirement[];
  missing_information: BriefMissingInformation[];
  vague_wording: BriefVagueWording[];
  clarification_questions: ClarificationQuestion[];
  deliverables: BriefRequirement[];
  assumptions: string[];
  constraints: string[];
  readiness: ReadinessSummary;
}

export interface AnalysisRequest {
  original_request: string;
}

export interface AnalysisResponse {
  original_request: string;
  extraction: RequirementExtractionResult;
  extracted_requirements: ExtractedRequirement[];
  evidence_validation: EvidenceValidationResult;
  confirmed_requirements: ValidatedRequirement[];
  unclear_requirements: ValidatedRequirement[];
  vague_wording: VagueWordingFinding[];
  missing_information: MissingInformationFinding[];
  clarification_questions: ClarificationQuestion[];
  project_brief: ProjectBrief;
  readiness_status: ReadinessLevel;
}
