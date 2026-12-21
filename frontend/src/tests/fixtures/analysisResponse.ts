// TEST ONLY. Produced by the backend pipeline with a stubbed Gemini reply; never imported by app code.
import type { AnalysisResponse } from "@/types/analysis";

export const analysisResponse: AnalysisResponse = {
  "original_request": "🚀 Build a modern, fast portal for customers. Customers can export PDF invoices. Add secure payments.",
  "extraction": {
    "original_request": "🚀 Build a modern, fast portal for customers. Customers can export PDF invoices. Add secure payments.",
    "requirements": [
      {
        "id": "REQ-001",
        "description": "Export PDF invoices.",
        "category": "functional",
        "evidence_quote": "Customers can export PDF invoices",
        "notes": null
      },
      {
        "id": "REQ-002",
        "description": "Support Stripe payments.",
        "category": "functional",
        "evidence_quote": null,
        "notes": "Model-provided evidence quote did not match the original request verbatim and was discarded."
      }
    ],
    "insufficient_input": false,
    "extraction_note": null
  },
  "extracted_requirements": [
    {
      "id": "REQ-001",
      "description": "Export PDF invoices.",
      "category": "functional",
      "evidence_quote": "Customers can export PDF invoices",
      "notes": null
    },
    {
      "id": "REQ-002",
      "description": "Support Stripe payments.",
      "category": "functional",
      "evidence_quote": null,
      "notes": "Model-provided evidence quote did not match the original request verbatim and was discarded."
    }
  ],
  "evidence_validation": {
    "original_request": "🚀 Build a modern, fast portal for customers. Customers can export PDF invoices. Add secure payments.",
    "validated_requirements": [
      {
        "id": "REQ-001",
        "original_id": null,
        "description": "Export PDF invoices.",
        "category": "functional",
        "classification": "CONFIRMED",
        "classification_reason": "Exact verbatim evidence verified in the original request with no detected ambiguity or unsupported details added in the description.",
        "evidence": {
          "is_exact_match": true,
          "match_status": "matched",
          "source_quote": "Customers can export PDF invoices",
          "start_offset": 45,
          "end_offset": 78,
          "occurrence_count": 1,
          "all_occurrences": [
            {
              "start": 45,
              "end": 78,
              "quote": "Customers can export PDF invoices",
              "occurrence_index": 0
            }
          ],
          "reason": "Exact evidence quote verified at character offsets [45, 78)."
        },
        "issues": [],
        "unsupported_assumptions": [],
        "notes": null
      },
      {
        "id": "REQ-002",
        "original_id": null,
        "description": "Support Stripe payments.",
        "category": "functional",
        "classification": "UNCLEAR",
        "classification_reason": "Classified as UNCLEAR because supporting evidence could not be verified: Evidence quote is empty or missing.",
        "evidence": {
          "is_exact_match": false,
          "match_status": "empty",
          "source_quote": null,
          "start_offset": null,
          "end_offset": null,
          "occurrence_count": 0,
          "all_occurrences": [],
          "reason": "Evidence quote is empty or missing."
        },
        "issues": [
          {
            "code": "missing_evidence",
            "message": "Evidence quote is empty or missing.",
            "detail": null
          }
        ],
        "unsupported_assumptions": [
          "Requirement is not backed by a verified verbatim quote from the original request."
        ],
        "notes": "Model-provided evidence quote did not match the original request verbatim and was discarded."
      }
    ],
    "missing_decisions": [],
    "confirmed_count": 1,
    "unclear_count": 1,
    "invalid_evidence_count": 1,
    "duplicate_id_warnings": []
  },
  "confirmed_requirements": [
    {
      "id": "REQ-001",
      "original_id": null,
      "description": "Export PDF invoices.",
      "category": "functional",
      "classification": "CONFIRMED",
      "classification_reason": "Exact verbatim evidence verified in the original request with no detected ambiguity or unsupported details added in the description.",
      "evidence": {
        "is_exact_match": true,
        "match_status": "matched",
        "source_quote": "Customers can export PDF invoices",
        "start_offset": 45,
        "end_offset": 78,
        "occurrence_count": 1,
        "all_occurrences": [
          {
            "start": 45,
            "end": 78,
            "quote": "Customers can export PDF invoices",
            "occurrence_index": 0
          }
        ],
        "reason": "Exact evidence quote verified at character offsets [45, 78)."
      },
      "issues": [],
      "unsupported_assumptions": [],
      "notes": null
    }
  ],
  "unclear_requirements": [
    {
      "id": "REQ-002",
      "original_id": null,
      "description": "Support Stripe payments.",
      "category": "functional",
      "classification": "UNCLEAR",
      "classification_reason": "Classified as UNCLEAR because supporting evidence could not be verified: Evidence quote is empty or missing.",
      "evidence": {
        "is_exact_match": false,
        "match_status": "empty",
        "source_quote": null,
        "start_offset": null,
        "end_offset": null,
        "occurrence_count": 0,
        "all_occurrences": [],
        "reason": "Evidence quote is empty or missing."
      },
      "issues": [
        {
          "code": "missing_evidence",
          "message": "Evidence quote is empty or missing.",
          "detail": null
        }
      ],
      "unsupported_assumptions": [
        "Requirement is not backed by a verified verbatim quote from the original request."
      ],
      "notes": "Model-provided evidence quote did not match the original request verbatim and was discarded."
    }
  ],
  "vague_wording": [
    {
      "id": "VAGUE-001",
      "category": "design",
      "source_phrase": "modern",
      "description": "A subjective modernity qualifier needs clarification.",
      "reason": "Modern does not specify a style, technology baseline, or measurable visual standard.",
      "clarification_question": "What does modern mean in this context, and how should it be measured?",
      "start_offset": 10,
      "end_offset": 16
    },
    {
      "id": "VAGUE-002",
      "category": "performance",
      "source_phrase": "fast",
      "description": "A speed expectation is not quantified.",
      "reason": "Fast requires an explicit metric and target.",
      "clarification_question": "What measurable response or processing time is required?",
      "start_offset": 18,
      "end_offset": 22
    },
    {
      "id": "VAGUE-003",
      "category": "security",
      "source_phrase": "secure",
      "description": "A security expectation needs specific controls.",
      "reason": "The term does not establish a threat model or measurable security requirement.",
      "clarification_question": "What security requirements, controls, and verification methods should apply?",
      "start_offset": 84,
      "end_offset": 90
    }
  ],
  "missing_information": [
    {
      "id": "Missing-001",
      "category": "performance",
      "description": "Specific performance expectations are missing.",
      "reason": "Response, load, and concurrency targets affect infrastructure and validation.",
      "clarification_question": "What measurable response time, throughput, and user/concurrency limits are required?",
      "related_requirement_id": null,
      "source_phrase": "fast",
      "start_offset": 18,
      "end_offset": 22
    },
    {
      "id": "Missing-002",
      "category": "security",
      "description": "Security controls and verification requirements are not specific.",
      "reason": "Security standards determine architecture, development controls, testing, and compliance.",
      "clarification_question": "Which security standards, controls, privacy rules, and verification tests apply?",
      "related_requirement_id": null,
      "source_phrase": "secure",
      "start_offset": 84,
      "end_offset": 90
    }
  ],
  "clarification_questions": [
    {
      "id": "Q-001",
      "question": "What exact information in the original request should be used to confirm 'Support Stripe payments'?",
      "priority": "HIGH",
      "category": "unclear_requirement",
      "reason": "This requirement has no verified source evidence.",
      "related_requirement_ids": [
        "REQ-002"
      ],
      "related_finding_ids": [
        "REQ-002"
      ],
      "source_phrase": null,
      "start_offset": null,
      "end_offset": null,
      "missing_information": false
    },
    {
      "id": "Q-002",
      "question": "What measurable response or processing time is required?",
      "priority": "MEDIUM",
      "category": "vague_wording",
      "reason": "Fast requires an explicit metric and target.",
      "related_requirement_ids": [],
      "related_finding_ids": [
        "VAGUE-002"
      ],
      "source_phrase": "fast",
      "start_offset": 18,
      "end_offset": 22,
      "missing_information": false
    },
    {
      "id": "Q-003",
      "question": "What security requirements, controls, and verification methods should apply?",
      "priority": "MEDIUM",
      "category": "vague_wording",
      "reason": "The term does not establish a threat model or measurable security requirement.",
      "related_requirement_ids": [],
      "related_finding_ids": [
        "VAGUE-003"
      ],
      "source_phrase": "secure",
      "start_offset": 84,
      "end_offset": 90,
      "missing_information": false
    },
    {
      "id": "Q-004",
      "question": "What measurable response time, throughput, and user/concurrency limits are required?",
      "priority": "MEDIUM",
      "category": "performance",
      "reason": "Response, load, and concurrency targets affect infrastructure and validation.",
      "related_requirement_ids": [],
      "related_finding_ids": [
        "Missing-001"
      ],
      "source_phrase": null,
      "start_offset": null,
      "end_offset": null,
      "missing_information": true
    },
    {
      "id": "Q-005",
      "question": "Which security standards, controls, privacy rules, and verification tests apply?",
      "priority": "MEDIUM",
      "category": "security",
      "reason": "Security standards determine architecture, development controls, testing, and compliance.",
      "related_requirement_ids": [],
      "related_finding_ids": [
        "Missing-002"
      ],
      "source_phrase": null,
      "start_offset": null,
      "end_offset": null,
      "missing_information": true
    },
    {
      "id": "Q-006",
      "question": "What does modern mean in this context, and how should it be measured?",
      "priority": "LOW",
      "category": "vague_wording",
      "reason": "Modern does not specify a style, technology baseline, or measurable visual standard.",
      "related_requirement_ids": [],
      "related_finding_ids": [
        "VAGUE-001"
      ],
      "source_phrase": "modern",
      "start_offset": 10,
      "end_offset": 16,
      "missing_information": false
    }
  ],
  "project_brief": {
    "project_title": "Build a modern fast portal for customers Customers",
    "project_summary": "🚀 Build a modern, fast portal for customers. Customers can export PDF invoices. Add secure payments.",
    "original_request": "🚀 Build a modern, fast portal for customers. Customers can export PDF invoices. Add secure payments.",
    "objectives": [
      "Export PDF invoices."
    ],
    "target_users": [
      "customers"
    ],
    "target_users_status": "Confirmed",
    "confirmed_requirements": [
      {
        "id": "REQ-001",
        "description": "Export PDF invoices.",
        "category": "functional",
        "source_phrase": "Customers can export PDF invoices",
        "start_offset": 45,
        "end_offset": 78
      }
    ],
    "unclear_requirements": [
      {
        "id": "REQ-002",
        "description": "Support Stripe payments.",
        "classification_reason": "Classified as UNCLEAR because supporting evidence could not be verified: Evidence quote is empty or missing.",
        "source_phrase": null,
        "start_offset": null,
        "end_offset": null
      }
    ],
    "missing_information": [
      {
        "id": "Missing-001",
        "category": "performance",
        "description": "Specific performance expectations are missing.",
        "reason": "Response, load, and concurrency targets affect infrastructure and validation.",
        "clarification_question": "What measurable response time, throughput, and user/concurrency limits are required?",
        "related_requirement_id": null
      },
      {
        "id": "Missing-002",
        "category": "security",
        "description": "Security controls and verification requirements are not specific.",
        "reason": "Security standards determine architecture, development controls, testing, and compliance.",
        "clarification_question": "Which security standards, controls, privacy rules, and verification tests apply?",
        "related_requirement_id": null
      }
    ],
    "vague_wording": [
      {
        "id": "VAGUE-001",
        "source_phrase": "modern",
        "category": "design",
        "explanation": "Modern does not specify a style, technology baseline, or measurable visual standard.",
        "clarification_question": "What does modern mean in this context, and how should it be measured?",
        "start_offset": 10,
        "end_offset": 16
      },
      {
        "id": "VAGUE-002",
        "source_phrase": "fast",
        "category": "performance",
        "explanation": "Fast requires an explicit metric and target.",
        "clarification_question": "What measurable response or processing time is required?",
        "start_offset": 18,
        "end_offset": 22
      },
      {
        "id": "VAGUE-003",
        "source_phrase": "secure",
        "category": "security",
        "explanation": "The term does not establish a threat model or measurable security requirement.",
        "clarification_question": "What security requirements, controls, and verification methods should apply?",
        "start_offset": 84,
        "end_offset": 90
      }
    ],
    "clarification_questions": [
      {
        "id": "Q-001",
        "question": "What exact information in the original request should be used to confirm 'Support Stripe payments'?",
        "priority": "HIGH",
        "category": "unclear_requirement",
        "reason": "This requirement has no verified source evidence.",
        "related_requirement_ids": [
          "REQ-002"
        ],
        "related_finding_ids": [
          "REQ-002"
        ],
        "source_phrase": null,
        "start_offset": null,
        "end_offset": null,
        "missing_information": false
      },
      {
        "id": "Q-002",
        "question": "What measurable response or processing time is required?",
        "priority": "MEDIUM",
        "category": "vague_wording",
        "reason": "Fast requires an explicit metric and target.",
        "related_requirement_ids": [],
        "related_finding_ids": [
          "VAGUE-002"
        ],
        "source_phrase": "fast",
        "start_offset": 18,
        "end_offset": 22,
        "missing_information": false
      },
      {
        "id": "Q-003",
        "question": "What security requirements, controls, and verification methods should apply?",
        "priority": "MEDIUM",
        "category": "vague_wording",
        "reason": "The term does not establish a threat model or measurable security requirement.",
        "related_requirement_ids": [],
        "related_finding_ids": [
          "VAGUE-003"
        ],
        "source_phrase": "secure",
        "start_offset": 84,
        "end_offset": 90,
        "missing_information": false
      },
      {
        "id": "Q-004",
        "question": "What measurable response time, throughput, and user/concurrency limits are required?",
        "priority": "MEDIUM",
        "category": "performance",
        "reason": "Response, load, and concurrency targets affect infrastructure and validation.",
        "related_requirement_ids": [],
        "related_finding_ids": [
          "Missing-001"
        ],
        "source_phrase": null,
        "start_offset": null,
        "end_offset": null,
        "missing_information": true
      },
      {
        "id": "Q-005",
        "question": "Which security standards, controls, privacy rules, and verification tests apply?",
        "priority": "MEDIUM",
        "category": "security",
        "reason": "Security standards determine architecture, development controls, testing, and compliance.",
        "related_requirement_ids": [],
        "related_finding_ids": [
          "Missing-002"
        ],
        "source_phrase": null,
        "start_offset": null,
        "end_offset": null,
        "missing_information": true
      },
      {
        "id": "Q-006",
        "question": "What does modern mean in this context, and how should it be measured?",
        "priority": "LOW",
        "category": "vague_wording",
        "reason": "Modern does not specify a style, technology baseline, or measurable visual standard.",
        "related_requirement_ids": [],
        "related_finding_ids": [
          "VAGUE-001"
        ],
        "source_phrase": "modern",
        "start_offset": 10,
        "end_offset": 16,
        "missing_information": false
      }
    ],
    "deliverables": [
      {
        "id": "REQ-001",
        "description": "Export PDF invoices.",
        "category": "functional",
        "source_phrase": "Customers can export PDF invoices",
        "start_offset": 45,
        "end_offset": 78
      }
    ],
    "assumptions": [
      "No assumptions are inferred by the brief generator."
    ],
    "constraints": [],
    "readiness": {
      "level": "not_ready",
      "understood_summary": "1 confirmed requirement(s) are supported by exact source evidence.",
      "unresolved_summary": "1 unclear requirement(s), 2 missing decision(s), and 6 clarification question(s) remain.",
      "assessment": "The project has blocking decisions or evidence gaps and is not implementation-ready.",
      "confirmed_requirement_count": 1,
      "unclear_requirement_count": 1,
      "missing_information_count": 2,
      "high_priority_question_count": 1
    }
  },
  "readiness_status": "not_ready"
};
