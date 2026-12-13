import { apiFetch } from "./api";
import { ENV } from "./env";

export const CEFR_LEVELS = ["A1", "A2", "B1", "B2", "C1", "C2"] as const;
export type CefrLevel = (typeof CEFR_LEVELS)[number];

export const CONTENT_BANK_TYPES = [
  "vocabulary",
  "sentence",
  "grammar",
  "speaking",
  "listening",
  "reading",
  "writing",
  "dialogue",
  "game_question",
] as const;
export type ContentBankType = (typeof CONTENT_BANK_TYPES)[number];

export const CONTENT_TYPE_LABELS: Record<ContentBankType, string> = {
  vocabulary: "Vocabulary",
  sentence: "Sentences",
  grammar: "Grammar",
  speaking: "Speaking",
  listening: "Listening",
  reading: "Reading",
  writing: "Writing",
  dialogue: "Dialogues",
  game_question: "Game Questions",
};

export const CONTENT_BANK_SKILLS = [
  "vocabulary",
  "grammar",
  "speaking",
  "listening",
  "reading",
  "writing",
  "game",
] as const;
export type ContentBankSkill = (typeof CONTENT_BANK_SKILLS)[number];

export const QA_STATUS_OPTIONS = ["NEEDS_REVIEW", "VERIFIED", "REJECTED"] as const;
export type ContentQaStatus = (typeof QA_STATUS_OPTIONS)[number] | string;

export const PUBLICATION_STATUS_OPTIONS = ["DRAFT", "PUBLISHED"] as const;
export type ContentPublicationStatus = (typeof PUBLICATION_STATUS_OPTIONS)[number] | string;

export type ContentBankItem = {
  id: string;
  slug: string;
  content_type: ContentBankType | string;
  skill: ContentBankSkill | string;
  sub_mode?: string | null;
  cefr_level: CefrLevel | string;
  topic: string;
  difficulty: number;
  title: string;
  prompt_en: string;
  prompt_vi?: string | null;
  ipa?: string | null;
  payload: Record<string, unknown>;
  source_attribution: Record<string, unknown>;
  license_provenance: Record<string, unknown>;
  generation_origin: string;
  qa_status: ContentQaStatus;
  publication_status: ContentPublicationStatus;
  near_dup_hash: string;
  reviewer_id?: string | null;
  review_notes?: string | null;
  reviewed_at?: string | null;
  published_at?: string | null;
  created_at?: string | null;
  updated_at?: string | null;
};

export type ContentBankListParams = {
  search?: string;
  content_type?: string;
  skill?: string;
  cefr_level?: string;
  topic?: string;
  source?: string;
  qa_status?: string;
  publication_status?: string;
  limit?: number;
  offset?: number;
};

export type ContentBankListResponse = {
  items: ContentBankItem[];
  total: number;
  limit: number;
  offset: number;
  has_more: boolean;
  db_content_bank_migrated: boolean;
};

export type ContentBankItemCreatePayload = {
  slug?: string;
  content_type: string;
  skill?: string;
  sub_mode?: string | null;
  cefr_level: string;
  topic?: string;
  difficulty?: number;
  title: string;
  prompt_en: string;
  prompt_vi?: string | null;
  ipa?: string | null;
  payload?: Record<string, unknown>;
  source_attribution?: Record<string, unknown> | string;
  license_provenance?: Record<string, unknown> | string;
  generation_origin?: string;
};

export type ContentBankItemUpdatePayload = Partial<ContentBankItemCreatePayload>;

export type ContentBankPreviewResponse = {
  id: string;
  slug: string;
  content_type: string;
  skill: string;
  sub_mode?: string | null;
  cefr_level: string;
  topic: string;
  difficulty: number;
  qa_status: string;
  publication_status: string;
  learner_visible: boolean;
  learner_card: {
    title: string;
    prompt_en: string;
    prompt_vi?: string | null;
    ipa?: string | null;
    options?: unknown;
    correct_answer?: unknown;
    explanation_vi?: string | null;
    examples?: unknown;
    sample_response?: string | null;
    alternative_expressions?: unknown;
    focus_criteria?: unknown;
    passage?: string | null;
    transcript?: string | null;
    dialogue_turns?: unknown;
    checklist?: unknown;
    payload: Record<string, unknown>;
  };
  provenance: {
    source_attribution: Record<string, unknown>;
    license_provenance: Record<string, unknown>;
    provenance_complete: boolean;
    provenance_error?: string | null;
  };
};

export type ContentBankReviewAction = "approve" | "reject" | "publish" | "unpublish";

export type ContentBankBulkDuplicate = {
  index: number;
  slug?: string | null;
  matched_slug?: string | null;
  similarity?: number;
  reason: string;
};

export type ContentBankBulkError = {
  index: number;
  slug?: string | null;
  error: string;
};

export type ContentBankBulkImportResponse = {
  dry_run: boolean;
  total_submitted: number;
  valid_count: number;
  created_count: number;
  duplicate_count: number;
  near_duplicate_count: number;
  error_count: number;
  duplicates: ContentBankBulkDuplicate[];
  near_duplicates: ContentBankBulkDuplicate[];
  errors: ContentBankBulkError[];
  sample_valid_slugs: string[];
};

export type ContentBankAuditLogEntry = {
  id: string;
  content_item_id?: string | null;
  item_slug?: string | null;
  actor_id?: string | null;
  action: string;
  previous_status?: string | null;
  new_status?: string | null;
  details: Record<string, unknown>;
  created_at?: string | null;
};

export type ContentBankAuditHistoryResponse = {
  items: ContentBankAuditLogEntry[];
  total: number;
  limit: number;
  offset: number;
  has_more: boolean;
  db_content_bank_migrated: boolean;
};

export type ContentBankDuplicateCollision = {
  reason: string;
  near_dup_hash: string;
  similarity: number;
  content_type: string;
  item_a: { id: string; slug: string; cefr_level: string; prompt_en: string };
  item_b: { id: string; slug: string; cefr_level: string; prompt_en: string };
};

export type ContentBankDuplicatesResponse = {
  db_collisions: ContentBankDuplicateCollision[];
  report_entries: Array<Record<string, unknown>>;
  total_db_collisions: number;
  total_report_entries: number;
  report_file_present: boolean;
  db_content_bank_migrated: boolean;
};

export type ContentBankCoverageCell = {
  staged_draft: number;
  validated: number;
  source_confirmed: number;
  human_reviewed: number;
  verified: number;
  published_learner_accessible: number;
  beta_target: number;
  beta_gap: number;
  long_term_target: number;
};

export type ContentBankCoverageResponse = {
  db_content_bank_migrated: boolean;
  cefr_levels: string[];
  content_types: string[];
  beta_targets: Record<string, number>;
  long_term_targets: Record<string, Record<string, number>>;
  matrix: Record<string, Record<string, ContentBankCoverageCell>>;
  totals_by_content_type: Record<string, ContentBankCoverageCell>;
  totals_by_cefr: Record<string, ContentBankCoverageCell>;
  totals: ContentBankCoverageCell;
  curated_starter_count?: number;
  staging_sources_loaded: string[];
};

export type ContentGapRow = {
  cefr_level: string;
  content_type: string;
  published_learner_accessible: number;
  verified: number;
  staged_draft: number;
  beta_target: number;
  beta_gap: number;
  long_term_target: number;
};

const baseUrl = `${ENV.backendUrl}/admin/content-bank`;

export const canPublishContentBankItem = (
  item: Pick<ContentBankItem, "qa_status" | "source_attribution" | "license_provenance">,
): boolean => {
  if (item.qa_status !== "VERIFIED") return false;
  const hasSource =
    item.source_attribution && Object.keys(item.source_attribution).length > 0;
  const hasLicense =
    item.license_provenance && Object.keys(item.license_provenance).length > 0;
  if (!hasSource || !hasLicense) return false;
  if (item.license_provenance.redistribution_safe === false) return false;
  return true;
};

export const formatProvenanceLabel = (
  item: Pick<ContentBankItem, "source_attribution" | "generation_origin">,
): string => {
  const attr = item.source_attribution || {};
  const primary =
    (typeof attr.primary_source === "string" && attr.primary_source) ||
    (typeof attr.source_name === "string" && attr.source_name) ||
    (typeof attr.reference === "string" && attr.reference) ||
    "";
  return primary || item.generation_origin || "editorial";
};

export const computeTopCoverageGaps = (
  coverage: ContentBankCoverageResponse,
  limit = 12,
): ContentGapRow[] => {
  const rows: ContentGapRow[] = [];
  for (const lvl of coverage.cefr_levels) {
    for (const ctype of coverage.content_types) {
      const cell = coverage.matrix?.[lvl]?.[ctype];
      if (!cell) continue;
      if (cell.beta_gap > 0 || cell.published_learner_accessible === 0) {
        rows.push({
          cefr_level: lvl,
          content_type: ctype,
          published_learner_accessible: cell.published_learner_accessible,
          verified: cell.verified,
          staged_draft: cell.staged_draft,
          beta_target: cell.beta_target,
          beta_gap: cell.beta_gap,
          long_term_target: cell.long_term_target,
        });
      }
    }
  }
  rows.sort((a, b) => {
    if (b.beta_gap !== a.beta_gap) return b.beta_gap - a.beta_gap;
    return b.long_term_target - a.long_term_target;
  });
  return rows.slice(0, limit);
};

export const listContentBankItems = async (
  params: ContentBankListParams = {},
): Promise<ContentBankListResponse> => {
  const query = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && String(value).trim() !== "") {
      query.set(key, String(value));
    }
  });
  const qs = query.toString();
  return apiFetch<ContentBankListResponse>(`${baseUrl}/items${qs ? `?${qs}` : ""}`);
};

export const createContentBankItem = async (
  payload: ContentBankItemCreatePayload,
): Promise<ContentBankItem> =>
  apiFetch<ContentBankItem>(`${baseUrl}/items`, {
    method: "POST",
    body: JSON.stringify(payload),
  });

export const updateContentBankItem = async (
  itemId: string,
  payload: ContentBankItemUpdatePayload,
): Promise<ContentBankItem> =>
  apiFetch<ContentBankItem>(`${baseUrl}/items/${encodeURIComponent(itemId)}`, {
    method: "PUT",
    body: JSON.stringify(payload),
  });

export const previewContentBankItem = async (
  itemId: string,
): Promise<ContentBankPreviewResponse> =>
  apiFetch<ContentBankPreviewResponse>(`${baseUrl}/items/${encodeURIComponent(itemId)}/preview`);

export const reviewContentBankItem = async (
  itemId: string,
  payload: {
    action: ContentBankReviewAction;
    review_notes?: string;
    approve_and_publish?: boolean;
  },
): Promise<ContentBankItem> =>
  apiFetch<ContentBankItem>(`${baseUrl}/items/${encodeURIComponent(itemId)}/review`, {
    method: "POST",
    body: JSON.stringify(payload),
  });

export const bulkImportContentBank = async (
  items: Array<Record<string, unknown>>,
  dryRun = true,
): Promise<ContentBankBulkImportResponse> =>
  apiFetch<ContentBankBulkImportResponse>(`${baseUrl}/bulk-import`, {
    method: "POST",
    body: JSON.stringify({ items, dry_run: dryRun }),
  });

export const listContentBankAuditHistory = async (params: {
  content_item_id?: string;
  action?: string;
  limit?: number;
  offset?: number;
} = {}): Promise<ContentBankAuditHistoryResponse> => {
  const query = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null && String(value).trim() !== "") {
      query.set(key, String(value));
    }
  });
  const qs = query.toString();
  return apiFetch<ContentBankAuditHistoryResponse>(
    `${baseUrl}/audit-history${qs ? `?${qs}` : ""}`,
  );
};

export const getContentBankDuplicates = async (): Promise<ContentBankDuplicatesResponse> =>
  apiFetch<ContentBankDuplicatesResponse>(`${baseUrl}/duplicates`);

export const getContentBankCoverage = async (): Promise<ContentBankCoverageResponse> =>
  apiFetch<ContentBankCoverageResponse>(`${baseUrl}/coverage`);
