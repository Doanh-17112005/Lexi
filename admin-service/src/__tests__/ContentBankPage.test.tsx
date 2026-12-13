import React from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { authStore } from "../lib/auth";
import {
  CEFR_LEVELS,
  CONTENT_BANK_TYPES,
  bulkImportContentBank,
  canPublishContentBankItem,
  computeTopCoverageGaps,
  createContentBankItem,
  getContentBankCoverage,
  getContentBankDuplicates,
  listContentBankAuditHistory,
  listContentBankItems,
  previewContentBankItem,
  reviewContentBankItem,
  updateContentBankItem,
  type ContentBankCoverageCell,
  type ContentBankCoverageResponse,
  type ContentBankItem,
} from "../lib/contentBankApi";
import {
  ContentBankPage,
  createDefaultContentBankForm,
  parseBulkImportInput,
  validateContentBankForm,
} from "../pages/ContentBankPage";
import { ContentAnalyticsPage } from "../pages/ContentAnalyticsPage";
import { ContentQaQueuePage } from "../pages/ContentQaQueuePage";

const jsonResponse = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });

const makeJwt = (secondsFromNow = 3600) => {
  const payload = btoa(
    JSON.stringify({ exp: Math.floor(Date.now() / 1000) + secondsFromNow }),
  );
  return `header.${payload}.signature`;
};

const makeStorage = () => {
  const store = new Map<string, string>();
  return {
    getItem: (key: string) => store.get(key) ?? null,
    setItem: (key: string, value: string) => {
      store.set(key, value);
    },
    removeItem: (key: string) => {
      store.delete(key);
    },
    clear: () => {
      store.clear();
    },
  };
};

const sampleCell = (
  overrides: Partial<ContentBankCoverageCell> = {},
): ContentBankCoverageCell => ({
  staged_draft: 10,
  validated: 10,
  source_confirmed: 10,
  human_reviewed: 0,
  verified: 0,
  published_learner_accessible: 0,
  beta_target: 50,
  beta_gap: 50,
  long_term_target: 500,
  ...overrides,
});

const sampleCoverage = (): ContentBankCoverageResponse => {
  const matrix: Record<string, Record<string, ContentBankCoverageCell>> = {};
  const totalsByCefr: Record<string, ContentBankCoverageCell> = {};
  const totalsByType: Record<string, ContentBankCoverageCell> = {};

  for (const lvl of CEFR_LEVELS) {
    matrix[lvl] = {};
    totalsByCefr[lvl] = sampleCell();
    for (const ctype of CONTENT_BANK_TYPES) {
      matrix[lvl][ctype] =
        lvl === "A1" && ctype === "vocabulary"
          ? sampleCell({
              staged_draft: 240,
              verified: 2,
              published_learner_accessible: 1,
              beta_target: 150,
              beta_gap: 149,
            })
          : sampleCell();
    }
  }
  for (const ctype of CONTENT_BANK_TYPES) {
    totalsByType[ctype] = sampleCell({ beta_target: 150, beta_gap: 149 });
  }
  return {
    db_content_bank_migrated: true,
    cefr_levels: [...CEFR_LEVELS],
    content_types: [...CONTENT_BANK_TYPES],
    beta_targets: { vocabulary: 1500 },
    long_term_targets: {},
    matrix,
    totals_by_content_type: totalsByType,
    totals_by_cefr: totalsByCefr,
    totals: sampleCell({
      staged_draft: 1040,
      validated: 1040,
      source_confirmed: 1040,
      verified: 2,
      published_learner_accessible: 1,
      beta_target: 5550,
      beta_gap: 5549,
      long_term_target: 33200,
    }),
    curated_starter_count: 20,
    staging_sources_loaded: ["cefr_vocab_staging.json"],
  };
};

describe("Content Bank Admin UI & API contracts", () => {
  beforeEach(() => {
    vi.stubGlobal("localStorage", makeStorage());
    vi.stubGlobal("window", {
      atob: (value: string) => atob(value),
      location: { href: "" },
    });
    authStore.accessToken = makeJwt(3600);
    authStore.refreshToken = "test-refresh-token";
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
  });

  it("enforces strict Publish gate client-side unless VERIFIED with safe provenance", () => {
    const baseItem: ContentBankItem = {
      id: "cb-1",
      slug: "grammar-b1-1",
      content_type: "grammar",
      skill: "grammar",
      cefr_level: "B1",
      topic: "daily",
      difficulty: 2,
      title: "First Conditional",
      prompt_en: "If it rains, we will stay inside.",
      payload: {},
      source_attribution: { primary_source: "CEFR Descriptors" },
      license_provenance: { license: "LexiLingo Original", redistribution_safe: true },
      generation_origin: "editorial",
      qa_status: "NEEDS_REVIEW",
      publication_status: "DRAFT",
      near_dup_hash: "abc123",
    };

    expect(canPublishContentBankItem(baseItem)).toBe(false);
    expect(canPublishContentBankItem({ ...baseItem, qa_status: "REJECTED" })).toBe(false);
    expect(
      canPublishContentBankItem({
        ...baseItem,
        qa_status: "VERIFIED",
        license_provenance: { license: "All rights reserved", redistribution_safe: false },
      }),
    ).toBe(false);
    expect(
      canPublishContentBankItem({
        ...baseItem,
        qa_status: "VERIFIED",
        source_attribution: {},
      }),
    ).toBe(false);
    expect(canPublishContentBankItem({ ...baseItem, qa_status: "VERIFIED" })).toBe(true);
  });

  it("validates ContentBankPage form and bulk import JSON inputs", () => {
    const defaults = createDefaultContentBankForm();
    expect(validateContentBankForm(defaults)).toContain("Title");
    expect(
      validateContentBankForm({
        ...defaults,
        title: "Sample",
        prompt_en: "Valid English prompt sentence.",
        payloadJson: "{invalid-json",
      }),
    ).toContain("valid JSON");
    expect(
      validateContentBankForm({
        ...defaults,
        title: "Sample",
        prompt_en: "Valid English prompt sentence.",
        payloadJson: '{"options": ["a", "b"]}',
      }),
    ).toBeNull();

    expect(parseBulkImportInput("").error).toBeTruthy();
    expect(parseBulkImportInput("{not json}").error).toContain("Invalid JSON");
    expect(parseBulkImportInput('{"items":[{"title":"A"}]}').items).toHaveLength(1);
    expect(parseBulkImportInput('[{"title":"A"},{"title":"B"}]').items).toHaveLength(2);
  });

  it("calls backend CRUD, dry-run bulk import, preview, QA review, audit, duplicates, and coverage routes", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(
        jsonResponse({
          items: [],
          total: 0,
          limit: 25,
          offset: 0,
          has_more: false,
          db_content_bank_migrated: true,
        }),
      )
      .mockResolvedValueOnce(jsonResponse({ id: "cb-1", qa_status: "NEEDS_REVIEW", publication_status: "DRAFT" }))
      .mockResolvedValueOnce(jsonResponse({ id: "cb-1", title: "Updated" }))
      .mockResolvedValueOnce(jsonResponse({ id: "cb-1", learner_visible: false }))
      .mockResolvedValueOnce(jsonResponse({ id: "cb-1", qa_status: "VERIFIED", publication_status: "DRAFT" }))
      .mockResolvedValueOnce(
        jsonResponse({
          dry_run: true,
          total_submitted: 1,
          valid_count: 1,
          created_count: 0,
          duplicate_count: 0,
          near_duplicate_count: 0,
          error_count: 0,
          duplicates: [],
          near_duplicates: [],
          errors: [],
          sample_valid_slugs: ["s-1"],
        }),
      )
      .mockResolvedValueOnce(jsonResponse({ items: [], total: 0, limit: 50, offset: 0, has_more: false, db_content_bank_migrated: true }))
      .mockResolvedValueOnce(jsonResponse({ db_collisions: [], report_entries: [], total_db_collisions: 0, total_report_entries: 0, report_file_present: false, db_content_bank_migrated: true }))
      .mockResolvedValueOnce(jsonResponse(sampleCoverage()));

    vi.stubGlobal("fetch", fetchMock);

    const listRes = await listContentBankItems({ content_type: "speaking", cefr_level: "B1" });
    expect(listRes.db_content_bank_migrated).toBe(true);
    expect(String(fetchMock.mock.calls[0][0])).toContain("/admin/content-bank/items?");
    expect(String(fetchMock.mock.calls[0][0])).toContain("content_type=speaking");

    await createContentBankItem({
      content_type: "speaking",
      cefr_level: "B1",
      title: "Hotel Check-in",
      prompt_en: "Ask politely for an early check-in.",
    });
    await updateContentBankItem("cb-1", { title: "Updated" });
    await previewContentBankItem("cb-1");
    await reviewContentBankItem("cb-1", { action: "approve", review_notes: "Verified" });
    const dryRes = await bulkImportContentBank([{ title: "x" }], true);
    expect(dryRes.dry_run).toBe(true);
    expect(JSON.parse(fetchMock.mock.calls[5][1].body).dry_run).toBe(true);

    await listContentBankAuditHistory({ action: "approve" });
    await getContentBankDuplicates();
    const covRes = await getContentBankCoverage();
    expect(covRes.totals.published_learner_accessible).toBe(1);
    expect(covRes.totals.staged_draft).toBe(1040);
  });

  it("computes priority missing CEFR x content-type gaps accurately", () => {
    const cov = sampleCoverage();
    const gaps = computeTopCoverageGaps(cov, 5);
    expect(gaps).toHaveLength(5);
    expect(gaps[0].cefr_level).toBe("A1");
    expect(gaps[0].content_type).toBe("vocabulary");
    expect(gaps[0].beta_gap).toBe(149);
  });

  it("renders ContentBankPage, ContentAnalyticsPage, and ContentQaQueuePage cleanly", () => {
    const bankHtml = renderToStaticMarkup(
      <MemoryRouter initialEntries={["/admin/content-bank"]}>
        <ContentBankPage />
      </MemoryRouter>,
    );
    expect(bankHtml).toContain("Content Bank Lifecycle");
    expect(bankHtml).toContain("Courses");
    expect(bankHtml).toContain("Lessons");
    expect(bankHtml).toContain("Topics");
    expect(bankHtml).toContain("Bulk Import");
    expect(bankHtml).toContain("Game Questions");

    const analyticsHtml = renderToStaticMarkup(
      <MemoryRouter initialEntries={["/admin/content-analytics"]}>
        <ContentAnalyticsPage />
      </MemoryRouter>,
    );
    expect(analyticsHtml).toContain("Content Analytics");

    const qaHtml = renderToStaticMarkup(
      <MemoryRouter initialEntries={["/admin/content-qa"]}>
        <ContentQaQueuePage />
      </MemoryRouter>,
    );
    expect(qaHtml).toContain("Content QA Queue");
    expect(qaHtml).toContain("Open Content Bank QA");
    expect(qaHtml).toContain("ContentAgent Jobs");
  });
});
