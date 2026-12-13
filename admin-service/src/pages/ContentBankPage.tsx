import React, { useCallback, useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import {
  CheckCircle,
  Eye,
  FileUp,
  History,
  Pencil,
  Plus,
  RefreshCw,
  ShieldAlert,
  Upload,
  XCircle,
} from "lucide-react";
import { DataTable } from "../components/DataTable";
import { EmptyState } from "../components/EmptyState";
import { SectionHeader } from "../components/SectionHeader";
import { StatCard } from "../components/StatCard";
import { StatusPill } from "../components/StatusPill";
import {
  CEFR_LEVELS,
  CONTENT_BANK_SKILLS,
  CONTENT_BANK_TYPES,
  CONTENT_TYPE_LABELS,
  PUBLICATION_STATUS_OPTIONS,
  QA_STATUS_OPTIONS,
  bulkImportContentBank,
  canPublishContentBankItem,
  createContentBankItem,
  formatProvenanceLabel,
  getContentBankCoverage,
  getContentBankDuplicates,
  listContentBankAuditHistory,
  listContentBankItems,
  previewContentBankItem,
  reviewContentBankItem,
  updateContentBankItem,
  type ContentBankAuditLogEntry,
  type ContentBankBulkImportResponse,
  type ContentBankCoverageResponse,
  type ContentBankDuplicatesResponse,
  type ContentBankItem,
  type ContentBankPreviewResponse,
  type ContentBankReviewAction,
  type ContentBankType,
} from "../lib/contentBankApi";

const PAGE_SIZE = 25;
const QUICK_TOPICS = ["general", "daily", "travel", "business", "science", "technology"];

export type ContentBankFormState = {
  slug: string;
  content_type: string;
  skill: string;
  sub_mode: string;
  cefr_level: string;
  topic: string;
  difficulty: number;
  title: string;
  prompt_en: string;
  prompt_vi: string;
  ipa: string;
  payloadJson: string;
  sourcePrimary: string;
  licenseName: string;
  redistributionSafe: boolean;
  generation_origin: string;
};

export const createDefaultContentBankForm = (): ContentBankFormState => ({
  slug: "",
  content_type: "grammar",
  skill: "grammar",
  sub_mode: "",
  cefr_level: "B1",
  topic: "general",
  difficulty: 2,
  title: "",
  prompt_en: "",
  prompt_vi: "",
  ipa: "",
  payloadJson: "{}",
  sourcePrimary: "CEFR Can-Do Descriptors + LexiLingo Editorial Authoring",
  licenseName: "LexiLingo Original Authored Content",
  redistributionSafe: true,
  generation_origin: "editorial",
});

export const validateContentBankForm = (form: ContentBankFormState): string | null => {
  if (!form.title.trim()) return "Title is required.";
  if (!form.prompt_en.trim()) return "English prompt / content is required.";
  if (!CONTENT_BANK_TYPES.includes(form.content_type as ContentBankType)) {
    return `Unsupported content type '${form.content_type}'.`;
  }
  if (!CEFR_LEVELS.includes(form.cefr_level as (typeof CEFR_LEVELS)[number])) {
    return `Unsupported CEFR level '${form.cefr_level}'.`;
  }
  if (form.payloadJson.trim()) {
    try {
      const parsed = JSON.parse(form.payloadJson);
      if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
        return "Payload must be a JSON object.";
      }
    } catch {
      return "Payload must be valid JSON.";
    }
  }
  return null;
};

export const parseBulkImportInput = (
  rawText: string,
): { items: Array<Record<string, unknown>>; error: string | null } => {
  if (!rawText.trim()) {
    return { items: [], error: "Paste JSON items or select a .json file first." };
  }
  try {
    const parsed = JSON.parse(rawText);
    const items = Array.isArray(parsed)
      ? parsed
      : parsed && typeof parsed === "object" && Array.isArray(parsed.items || parsed.records)
        ? parsed.items || parsed.records
        : null;
    if (!items) {
      return { items: [], error: "JSON must be an array or an object with 'items' / 'records'." };
    }
    return { items: items as Array<Record<string, unknown>>, error: null };
  } catch (err: unknown) {
    return {
      items: [],
      error: `Invalid JSON: ${err instanceof Error ? err.message : "parse error"}`,
    };
  }
};

const qaTone = (status: string): "success" | "warning" | "danger" | "neutral" => {
  if (status === "VERIFIED") return "success";
  if (status === "REJECTED") return "danger";
  if (status === "NEEDS_REVIEW") return "warning";
  return "neutral";
};

const pubTone = (status: string): "success" | "warning" | "neutral" => {
  if (status === "PUBLISHED") return "success";
  if (status === "DRAFT") return "warning";
  return "neutral";
};

type ActiveTab = "items" | "audit" | "duplicates";

export const ContentBankPage = () => {
  const [searchParams] = useSearchParams();
  const [activeTab, setActiveTab] = useState<ActiveTab>("items");

  const [items, setItems] = useState<ContentBankItem[]>([]);
  const [total, setTotal] = useState(0);
  const [migrated, setMigrated] = useState(true);
  const [coverage, setCoverage] = useState<ContentBankCoverageResponse | null>(null);
  const [auditLogs, setAuditLogs] = useState<ContentBankAuditLogEntry[]>([]);
  const [auditTotal, setAuditTotal] = useState(0);
  const [duplicates, setDuplicates] = useState<ContentBankDuplicatesResponse | null>(null);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  // Filters
  const [search, setSearch] = useState("");
  const [contentTypeFilter, setContentTypeFilter] = useState(
    searchParams.get("content_type") || "",
  );
  const [cefrFilter, setCefrFilter] = useState(searchParams.get("cefr_level") || "");
  const [topicFilter, setTopicFilter] = useState("");
  const [sourceFilter, setSourceFilter] = useState("");
  const [qaFilter, setQaFilter] = useState(searchParams.get("qa_status") || "");
  const [pubFilter, setPubFilter] = useState(
    searchParams.get("publication_status") || "",
  );
  const [page, setPage] = useState(0);

  // Create / Edit Modal
  const [showFormModal, setShowFormModal] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [form, setForm] = useState<ContentBankFormState>(createDefaultContentBankForm);
  const [formError, setFormError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  // Preview & QA Modal
  const [previewData, setPreviewData] = useState<ContentBankPreviewResponse | null>(null);
  const [previewLoading, setPreviewLoading] = useState(false);
  const [reviewNotes, setReviewNotes] = useState("");
  const [reviewing, setReviewing] = useState(false);

  // Bulk Import Modal
  const [showBulkModal, setShowBulkModal] = useState(false);
  const [bulkJsonText, setBulkJsonText] = useState("");
  const [bulkDryRun, setBulkDryRun] = useState(true);
  const [bulkResult, setBulkResult] = useState<ContentBankBulkImportResponse | null>(null);
  const [bulkError, setBulkError] = useState<string | null>(null);
  const [bulkRunning, setBulkRunning] = useState(false);

  const loadCoverage = useCallback(async () => {
    try {
      const cov = await getContentBankCoverage();
      setCoverage(cov);
      setMigrated(cov.db_content_bank_migrated);
    } catch {
      // Non-fatal: list call will surface auth/API errors cleanly
    }
  }, []);

  const loadItems = useCallback(
    async (pageIndex = page) => {
      setLoading(true);
      setError(null);
      try {
        const res = await listContentBankItems({
          search: search || undefined,
          content_type: contentTypeFilter || undefined,
          cefr_level: cefrFilter || undefined,
          topic: topicFilter || undefined,
          source: sourceFilter || undefined,
          qa_status: qaFilter || undefined,
          publication_status: pubFilter || undefined,
          limit: PAGE_SIZE,
          offset: pageIndex * PAGE_SIZE,
        });
        setItems(res.items || []);
        setTotal(res.total || 0);
        setMigrated(res.db_content_bank_migrated);
      } catch (err: unknown) {
        setError(err instanceof Error ? err.message : "Failed to load Content Bank items");
      } finally {
        setLoading(false);
      }
    },
    [
      page,
      search,
      contentTypeFilter,
      cefrFilter,
      topicFilter,
      sourceFilter,
      qaFilter,
      pubFilter,
    ],
  );

  const loadAuditHistory = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await listContentBankAuditHistory({ limit: 50, offset: 0 });
      setAuditLogs(res.items || []);
      setAuditTotal(res.total || 0);
      setMigrated(res.db_content_bank_migrated);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to load audit history");
    } finally {
      setLoading(false);
    }
  }, []);

  const loadDuplicates = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await getContentBankDuplicates();
      setDuplicates(res);
      setMigrated(res.db_content_bank_migrated);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to load duplicate report");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadCoverage();
  }, [loadCoverage]);

  useEffect(() => {
    if (activeTab === "items") void loadItems(page);
    if (activeTab === "audit") void loadAuditHistory();
    if (activeTab === "duplicates") void loadDuplicates();
  }, [activeTab, page, loadItems, loadAuditHistory, loadDuplicates]);

  const openCreateModal = () => {
    setEditingId(null);
    setForm(createDefaultContentBankForm());
    setFormError(null);
    setShowFormModal(true);
  };

  const openEditModal = (item: ContentBankItem) => {
    setEditingId(item.id);
    setFormError(null);
    const src = item.source_attribution || {};
    const lic = item.license_provenance || {};
    setForm({
      slug: item.slug,
      content_type: item.content_type,
      skill: item.skill,
      sub_mode: item.sub_mode || "",
      cefr_level: item.cefr_level,
      topic: item.topic || "general",
      difficulty: item.difficulty || 1,
      title: item.title,
      prompt_en: item.prompt_en,
      prompt_vi: item.prompt_vi || "",
      ipa: item.ipa || "",
      payloadJson: JSON.stringify(item.payload || {}, null, 2),
      sourcePrimary: String(src.primary_source || src.source_name || src.reference || ""),
      licenseName: String(lic.license || ""),
      redistributionSafe: lic.redistribution_safe !== false,
      generation_origin: item.generation_origin || "editorial",
    });
    setShowFormModal(true);
  };

  const handleSaveForm = async (e: React.FormEvent) => {
    e.preventDefault();
    const validationError = validateContentBankForm(form);
    if (validationError) {
      setFormError(validationError);
      return;
    }

    setSaving(true);
    setFormError(null);
    try {
      const parsedPayload = form.payloadJson.trim()
        ? (JSON.parse(form.payloadJson) as Record<string, unknown>)
        : {};
      const body = {
        slug: form.slug.trim() || undefined,
        content_type: form.content_type,
        skill: form.skill,
        sub_mode: form.sub_mode.trim() || null,
        cefr_level: form.cefr_level,
        topic: form.topic.trim() || "general",
        difficulty: Number(form.difficulty) || 1,
        title: form.title.trim(),
        prompt_en: form.prompt_en.trim(),
        prompt_vi: form.prompt_vi.trim() || null,
        ipa: form.ipa.trim() || null,
        payload: parsedPayload,
        source_attribution: form.sourcePrimary.trim()
          ? { primary_source: form.sourcePrimary.trim() }
          : {},
        license_provenance: form.licenseName.trim()
          ? {
              license: form.licenseName.trim(),
              redistribution_safe: form.redistributionSafe,
            }
          : {},
        generation_origin: form.generation_origin.trim() || "editorial",
      };

      if (editingId) {
        await updateContentBankItem(editingId, body);
        setNotice("Updated content item (re-queued for QA review if previously verified).");
      } else {
        await createContentBankItem(body);
        setNotice("Created content item in NEEDS_REVIEW / DRAFT state.");
      }
      setShowFormModal(false);
      await Promise.all([loadItems(page), loadCoverage()]);
    } catch (err: unknown) {
      setFormError(err instanceof Error ? err.message : "Failed to save content item");
    } finally {
      setSaving(false);
    }
  };

  const openPreview = async (itemId: string) => {
    setPreviewLoading(true);
    setReviewNotes("");
    setError(null);
    try {
      const data = await previewContentBankItem(itemId);
      setPreviewData(data);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to load learner preview");
    } finally {
      setPreviewLoading(false);
    }
  };

  const handleReviewAction = async (
    itemId: string,
    action: ContentBankReviewAction,
    notes?: string,
  ) => {
    setReviewing(true);
    setError(null);
    setNotice(null);
    try {
      const updated = await reviewContentBankItem(itemId, {
        action,
        review_notes: notes?.trim() || undefined,
      });
      setNotice(
        `Item '${updated.slug}' -> ${updated.qa_status} / ${updated.publication_status}`,
      );
      if (previewData?.id === itemId) {
        const refreshedPreview = await previewContentBankItem(itemId);
        setPreviewData(refreshedPreview);
      }
      await Promise.all([loadItems(page), loadCoverage()]);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : `Failed to ${action} item`);
    } finally {
      setReviewing(false);
    }
  };

  const handleBulkFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setBulkError(null);
    const text = await file.text();
    setBulkJsonText(text);
  };

  const handleRunBulkImport = async () => {
    const { items: parsedItems, error: parseErr } = parseBulkImportInput(bulkJsonText);
    if (parseErr) {
      setBulkError(parseErr);
      return;
    }

    setBulkRunning(true);
    setBulkError(null);
    try {
      const res = await bulkImportContentBank(parsedItems, bulkDryRun);
      setBulkResult(res);
      if (!res.dry_run) {
        setNotice(
          `Bulk import committed: ${res.created_count} created as NEEDS_REVIEW/DRAFT (${res.duplicate_count} duplicates, ${res.near_duplicate_count} near-dups skipped).`,
        );
        await Promise.all([loadItems(0), loadCoverage()]);
      }
    } catch (err: unknown) {
      setBulkError(err instanceof Error ? err.message : "Bulk import failed");
    } finally {
      setBulkRunning(false);
    }
  };

  return (
    <div className="stack">
      <SectionHeader
        title="Content Bank Lifecycle"
        description="Manage CEFR A1–C2 multi-skill learning items, dry-run bulk imports, strict QA gates, and honest coverage telemetry."
        action={
          <div className="inline-actions" style={{ flexWrap: "wrap" }}>
            <Link className="btn-secondary" to="/admin/courses">
              Courses
            </Link>
            <Link className="btn-secondary" to="/admin/lessons">
              Lessons
            </Link>
            <Link className="btn-secondary" to="/admin/topics">
              Topics
            </Link>
            <Link className="btn-secondary" to="/admin/content-qa">
              Content QA
            </Link>
            <Link className="btn-secondary" to="/admin/content-analytics">
              Coverage Analytics
            </Link>
          </div>
        }
      />

      {!migrated && (
        <div className="notification-callout warning">
          <div className="notification-callout-title">
            <ShieldAlert size={16} /> Content Bank tables pending live DB migration (`g1b2c3d4e5f6`)
          </div>
          <p>
            Reads degrade safely without crashing; run the verified Alembic migration runbook before importing or publishing DB items.
          </p>
        </div>
      )}

      {error && <div className="form-error">{error}</div>}
      {notice && (
        <div className="info-callout">
          <p>{notice}</p>
        </div>
      )}

      <div className="card-grid">
        <StatCard
          label="Staged / Draft"
          value={String(coverage?.totals?.staged_draft ?? 0)}
          note="Disk staging + DB drafts (not learner-visible)"
          accent="orange"
        />
        <StatCard
          label="Verified (QA)"
          value={String(coverage?.totals?.verified ?? 0)}
          note={`Reviewed: ${coverage?.totals?.human_reviewed ?? 0}`}
          accent="ink"
        />
        <StatCard
          label="Published (Learner)"
          value={String(coverage?.totals?.published_learner_accessible ?? 0)}
          note="Strictly VERIFIED + PUBLISHED DB items"
          accent="teal"
        />
        <StatCard
          label="Beta Target Gap"
          value={String(coverage?.totals?.beta_gap ?? 0)}
          note={`Target: ${coverage?.totals?.beta_target ?? 0}`}
          accent="berry"
        />
      </div>

      {/* Tab Row */}
      <div className="tab-row">
        <button
          type="button"
          className={activeTab === "items" ? "tab active" : "tab"}
          onClick={() => setActiveTab("items")}
        >
          Content Bank Items ({total})
        </button>
        <button
          type="button"
          className={activeTab === "audit" ? "tab active" : "tab"}
          onClick={() => setActiveTab("audit")}
        >
          <History size={14} style={{ marginRight: 6, verticalAlign: "middle" }} />
          Audit History ({auditTotal})
        </button>
        <button
          type="button"
          className={activeTab === "duplicates" ? "tab active" : "tab"}
          onClick={() => setActiveTab("duplicates")}
        >
          Duplicate Reports (
          {(duplicates?.total_db_collisions ?? 0) + (duplicates?.total_report_entries ?? 0)})
        </button>
      </div>

      {activeTab === "items" && (
        <>
          {/* Quick Content Type Switcher */}
          <div className="panel" style={{ gap: 12 }}>
            <div className="tab-row">
              <button
                type="button"
                className={contentTypeFilter === "" ? "tab active" : "tab"}
                onClick={() => {
                  setPage(0);
                  setContentTypeFilter("");
                }}
              >
                All Types
              </button>
              {CONTENT_BANK_TYPES.map((ctype) => (
                <button
                  key={ctype}
                  type="button"
                  className={contentTypeFilter === ctype ? "tab active" : "tab"}
                  onClick={() => {
                    setPage(0);
                    setContentTypeFilter(ctype);
                  }}
                >
                  {CONTENT_TYPE_LABELS[ctype]}
                </button>
              ))}
            </div>

            <div className="inline-actions" style={{ flexWrap: "wrap" }}>
              <input
                aria-label="Search content bank"
                placeholder="Search slug, title, prompt..."
                value={search}
                onChange={(e) => {
                  setPage(0);
                  setSearch(e.target.value);
                }}
                style={{ minWidth: 220, flex: 1 }}
              />
              <select
                aria-label="Filter CEFR level"
                value={cefrFilter}
                onChange={(e) => {
                  setPage(0);
                  setCefrFilter(e.target.value);
                }}
              >
                <option value="">All CEFR</option>
                {CEFR_LEVELS.map((lvl) => (
                  <option key={lvl} value={lvl}>
                    {lvl}
                  </option>
                ))}
              </select>
              <select
                aria-label="Filter topic"
                value={topicFilter}
                onChange={(e) => {
                  setPage(0);
                  setTopicFilter(e.target.value);
                }}
              >
                <option value="">All Topics</option>
                {QUICK_TOPICS.map((t) => (
                  <option key={t} value={t}>
                    {t}
                  </option>
                ))}
              </select>
              <input
                aria-label="Filter source"
                placeholder="Source / origin..."
                value={sourceFilter}
                onChange={(e) => {
                  setPage(0);
                  setSourceFilter(e.target.value);
                }}
                style={{ width: 150 }}
              />
              <select
                aria-label="Filter QA status"
                value={qaFilter}
                onChange={(e) => {
                  setPage(0);
                  setQaFilter(e.target.value);
                }}
              >
                <option value="">All QA</option>
                {QA_STATUS_OPTIONS.map((q) => (
                  <option key={q} value={q}>
                    {q}
                  </option>
                ))}
              </select>
              <select
                aria-label="Filter publication status"
                value={pubFilter}
                onChange={(e) => {
                  setPage(0);
                  setPubFilter(e.target.value);
                }}
              >
                <option value="">All Pub Status</option>
                {PUBLICATION_STATUS_OPTIONS.map((p) => (
                  <option key={p} value={p}>
                    {p}
                  </option>
                ))}
              </select>
              <button
                type="button"
                className="btn-secondary"
                onClick={() => void loadItems(page)}
              >
                <RefreshCw size={14} /> Refresh
              </button>
              <button
                type="button"
                className="btn-secondary"
                onClick={() => {
                  setBulkError(null);
                  setBulkResult(null);
                  setBulkDryRun(true);
                  setShowBulkModal(true);
                }}
              >
                <Upload size={14} /> Bulk Import
              </button>
              <button type="button" className="btn-primary" onClick={openCreateModal}>
                <Plus size={14} /> New Item
              </button>
            </div>
          </div>

          <div className="panel">
            {loading ? (
              <div className="loading">Loading content bank items...</div>
            ) : items.length === 0 ? (
              <EmptyState
                title="No Content Bank items found"
                description="Create an item or run a dry-run bulk import to populate NEEDS_REVIEW drafts."
                action={
                  <button type="button" className="btn-primary" onClick={openCreateModal}>
                    <Plus size={14} /> Create First Item
                  </button>
                }
              />
            ) : (
              <DataTable
                columns={[
                  {
                    header: "Item",
                    render: (row) => (
                      <div>
                        <div className="table-title">{row.title}</div>
                        <div className="table-sub">
                          {row.slug}
                          {row.sub_mode ? ` · ${row.sub_mode}` : ""}
                        </div>
                        <div className="table-meta" style={{ maxWidth: 340, marginTop: 4 }}>
                          {row.prompt_en.slice(0, 120)}
                          {row.prompt_en.length > 120 ? "..." : ""}
                        </div>
                      </div>
                    ),
                  },
                  {
                    header: "Type / CEFR",
                    render: (row) => (
                      <div>
                        <div className="table-title">
                          {CONTENT_TYPE_LABELS[row.content_type as ContentBankType] ||
                            row.content_type}
                        </div>
                        <div className="table-sub">
                          {row.cefr_level} · {row.skill} · {row.topic}
                        </div>
                      </div>
                    ),
                  },
                  {
                    header: "Provenance",
                    render: (row) => (
                      <div style={{ maxWidth: 200 }}>
                        <div className="table-meta">{formatProvenanceLabel(row)}</div>
                        <div className="table-sub">{row.generation_origin}</div>
                      </div>
                    ),
                  },
                  {
                    header: "QA / Pub Gate",
                    render: (row) => (
                      <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                        <StatusPill tone={qaTone(row.qa_status)} label={row.qa_status} />
                        <StatusPill
                          tone={pubTone(row.publication_status)}
                          label={row.publication_status}
                        />
                      </div>
                    ),
                    align: "center",
                  },
                  {
                    header: "Actions",
                    render: (row) => {
                      const canPublish = canPublishContentBankItem(row);
                      return (
                        <div className="table-actions" style={{ flexWrap: "wrap" }}>
                          <button
                            type="button"
                            className="btn-secondary"
                            onClick={() => void openPreview(row.id)}
                          >
                            <Eye size={13} /> Preview
                          </button>
                          <button
                            type="button"
                            className="btn-secondary"
                            onClick={() => openEditModal(row)}
                          >
                            <Pencil size={13} /> Edit
                          </button>
                          <button
                            type="button"
                            className="btn-secondary"
                            disabled={reviewing || row.qa_status === "VERIFIED"}
                            onClick={() => void handleReviewAction(row.id, "approve")}
                          >
                            <CheckCircle size={13} /> Approve
                          </button>
                          {row.publication_status !== "PUBLISHED" ? (
                            <button
                              type="button"
                              className="btn-primary"
                              disabled={reviewing || !canPublish}
                              title={
                                canPublish
                                  ? "Publish to learners"
                                  : "Must be VERIFIED with complete provenance before publishing"
                              }
                              onClick={() => void handleReviewAction(row.id, "publish")}
                            >
                              Publish
                            </button>
                          ) : (
                            <button
                              type="button"
                              className="btn-secondary"
                              disabled={reviewing}
                              onClick={() => void handleReviewAction(row.id, "unpublish")}
                            >
                              Unpublish
                            </button>
                          )}
                          <button
                            type="button"
                            className="ghost-button small danger"
                            disabled={reviewing}
                            onClick={() => void handleReviewAction(row.id, "reject")}
                          >
                            <XCircle size={13} /> Reject
                          </button>
                        </div>
                      );
                    },
                    align: "right",
                  },
                ]}
                rows={items}
              />
            )}

            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
              <span className="table-meta">
                Page {page + 1} · Total {total}
              </span>
              <div className="inline-actions">
                <button
                  type="button"
                  className="btn-secondary"
                  disabled={page === 0}
                  onClick={() => setPage((p) => Math.max(0, p - 1))}
                >
                  Previous
                </button>
                <button
                  type="button"
                  className="btn-secondary"
                  disabled={(page + 1) * PAGE_SIZE >= total}
                  onClick={() => setPage((p) => p + 1)}
                >
                  Next
                </button>
              </div>
            </div>
          </div>
        </>
      )}

      {activeTab === "audit" && (
        <div className="panel">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <h3 style={{ margin: 0 }}>Content Bank Audit History</h3>
            <button type="button" className="btn-secondary" onClick={() => void loadAuditHistory()}>
              <RefreshCw size={14} /> Refresh
            </button>
          </div>
          {loading ? (
            <div className="loading">Loading audit trail...</div>
          ) : auditLogs.length === 0 ? (
            <EmptyState title="No audit logs yet" description="Imports, edits, approvals, and publish events appear here." />
          ) : (
            <DataTable
              columns={[
                {
                  header: "Timestamp",
                  render: (row) => (
                    <span className="table-meta">
                      {row.created_at ? new Date(row.created_at).toLocaleString() : "—"}
                    </span>
                  ),
                },
                {
                  header: "Action",
                  render: (row) => <StatusPill tone="info" label={row.action} />,
                },
                {
                  header: "Item Slug",
                  render: (row) => (
                    <span className="table-title">{row.item_slug || "batch / system"}</span>
                  ),
                },
                {
                  header: "Transition",
                  render: (row) => (
                    <span className="table-meta">
                      {row.previous_status || "—"} → {row.new_status || "—"}
                    </span>
                  ),
                },
                {
                  header: "Details",
                  render: (row) => (
                    <span className="table-sub">
                      {JSON.stringify(row.details || {}).slice(0, 120)}
                    </span>
                  ),
                },
              ]}
              rows={auditLogs}
            />
          )}
        </div>
      )}

      {activeTab === "duplicates" && (
        <div className="panel">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <div>
              <h3 style={{ margin: 0 }}>Duplicate & Near-Duplicate Reports</h3>
              <div className="table-sub">
                Live DB `near_dup_hash` / Jaccard &ge; 0.85 collisions + `content_bank/duplicate_report.json` (
                {duplicates?.report_file_present ? "report present" : "no static report file"})
              </div>
            </div>
            <button type="button" className="btn-secondary" onClick={() => void loadDuplicates()}>
              <RefreshCw size={14} /> Refresh
            </button>
          </div>

          {loading ? (
            <div className="loading">Checking duplicates...</div>
          ) : !duplicates?.db_collisions.length && !duplicates?.report_entries.length ? (
            <EmptyState
              title="No duplicate collisions detected"
              description="Database items and staging duplicate reports show zero collisions."
            />
          ) : (
            <div className="stack">
              {duplicates.db_collisions.length > 0 && (
                <div className="panel-inner">
                  <h4>DB Near-Duplicate Collisions ({duplicates.total_db_collisions})</h4>
                  <DataTable
                    columns={[
                      {
                        header: "Type / Reason",
                        render: (row) => (
                          <div>
                            <div className="table-title">{row.content_type}</div>
                            <div className="table-sub">
                              {row.reason} ({Math.round(row.similarity * 100)}%)
                            </div>
                          </div>
                        ),
                      },
                      {
                        header: "Item A",
                        render: (row) => (
                          <div>
                            <div className="table-title">{row.item_a.slug}</div>
                            <div className="table-sub">{row.item_a.prompt_en}</div>
                          </div>
                        ),
                      },
                      {
                        header: "Item B",
                        render: (row) => (
                          <div>
                            <div className="table-title">{row.item_b.slug}</div>
                            <div className="table-sub">{row.item_b.prompt_en}</div>
                          </div>
                        ),
                      },
                    ]}
                    rows={duplicates.db_collisions}
                  />
                </div>
              )}

              {duplicates.report_entries.length > 0 && (
                <div className="panel-inner">
                  <h4>Staging Report Entries ({duplicates.total_report_entries})</h4>
                  <DataTable
                    columns={[
                      {
                        header: "Entry",
                        render: (row) => (
                          <span className="table-sub">{JSON.stringify(row)}</span>
                        ),
                      },
                    ]}
                    rows={duplicates.report_entries.slice(0, 50)}
                  />
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* Create / Edit Modal */}
      {showFormModal && (
        <div className="modal-overlay" onClick={() => setShowFormModal(false)}>
          <div
            className="modal-content"
            style={{ maxWidth: 680 }}
            onClick={(e) => e.stopPropagation()}
          >
            <h3>{editingId ? "Edit Content Bank Item" : "New Content Bank Item"}</h3>
            {formError && <div className="form-error">{formError}</div>}
            <form className="form" onSubmit={handleSaveForm}>
              <div className="form-row">
                <label>
                  Content Type
                  <select
                    value={form.content_type}
                    onChange={(e) => setForm({ ...form, content_type: e.target.value })}
                  >
                    {CONTENT_BANK_TYPES.map((t) => (
                      <option key={t} value={t}>
                        {CONTENT_TYPE_LABELS[t]}
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  Skill
                  <select
                    value={form.skill}
                    onChange={(e) => setForm({ ...form, skill: e.target.value })}
                  >
                    {CONTENT_BANK_SKILLS.map((s) => (
                      <option key={s} value={s}>
                        {s}
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  CEFR Level
                  <select
                    value={form.cefr_level}
                    onChange={(e) => setForm({ ...form, cefr_level: e.target.value })}
                  >
                    {CEFR_LEVELS.map((l) => (
                      <option key={l} value={l}>
                        {l}
                      </option>
                    ))}
                  </select>
                </label>
              </div>

              <div className="form-row">
                <label>
                  Topic
                  <input
                    value={form.topic}
                    onChange={(e) => setForm({ ...form, topic: e.target.value })}
                    placeholder="general / daily / travel / business"
                  />
                </label>
                <label>
                  Sub-mode (optional)
                  <input
                    value={form.sub_mode}
                    onChange={(e) => setForm({ ...form, sub_mode: e.target.value })}
                    placeholder="e.g. read_aloud, email, flashcard"
                  />
                </label>
                <label>
                  Difficulty (1–5)
                  <input
                    type="number"
                    min={1}
                    max={5}
                    value={form.difficulty}
                    onChange={(e) =>
                      setForm({ ...form, difficulty: Number(e.target.value) || 1 })
                    }
                  />
                </label>
              </div>

              <div className="form-row">
                <label>
                  Title
                  <input
                    value={form.title}
                    onChange={(e) => setForm({ ...form, title: e.target.value })}
                    placeholder="Concise item title"
                  />
                </label>
                <label>
                  Slug (auto-generated if blank)
                  <input
                    value={form.slug}
                    onChange={(e) => setForm({ ...form, slug: e.target.value })}
                    placeholder="optional-unique-slug"
                  />
                </label>
              </div>

              <label>
                English Prompt / Stem
                <textarea
                  rows={3}
                  value={form.prompt_en}
                  onChange={(e) => setForm({ ...form, prompt_en: e.target.value })}
                />
              </label>

              <div className="form-row">
                <label>
                  Vietnamese Hint / Prompt (optional)
                  <textarea
                    rows={2}
                    value={form.prompt_vi}
                    onChange={(e) => setForm({ ...form, prompt_vi: e.target.value })}
                  />
                </label>
                <label>
                  IPA (optional)
                  <input
                    value={form.ipa}
                    onChange={(e) => setForm({ ...form, ipa: e.target.value })}
                    placeholder="/.../"
                  />
                </label>
              </div>

              <label>
                Structured Payload (JSON)
                <textarea
                  rows={4}
                  value={form.payloadJson}
                  onChange={(e) => setForm({ ...form, payloadJson: e.target.value })}
                />
              </label>

              <div className="form-row">
                <label>
                  Source Attribution
                  <input
                    value={form.sourcePrimary}
                    onChange={(e) => setForm({ ...form, sourcePrimary: e.target.value })}
                  />
                </label>
                <label>
                  License Provenance
                  <input
                    value={form.licenseName}
                    onChange={(e) => setForm({ ...form, licenseName: e.target.value })}
                  />
                </label>
              </div>

              <label className="checkbox" style={{ flexDirection: "row" }}>
                <input
                  type="checkbox"
                  checked={form.redistributionSafe}
                  onChange={(e) =>
                    setForm({ ...form, redistributionSafe: e.target.checked })
                  }
                />
                Redistribution-safe provenance confirmed
              </label>

              <div className="inline-actions" style={{ justifyContent: "flex-end" }}>
                <button
                  type="button"
                  className="btn-secondary"
                  onClick={() => setShowFormModal(false)}
                  disabled={saving}
                >
                  Cancel
                </button>
                <button type="submit" className="btn-primary" disabled={saving}>
                  {saving ? "Saving..." : editingId ? "Save Changes" : "Create Draft"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Learner Preview & QA Modal */}
      {(previewData || previewLoading) && (
        <div className="modal-overlay" onClick={() => setPreviewData(null)}>
          <div
            className="modal-content"
            style={{ maxWidth: 680 }}
            onClick={(e) => e.stopPropagation()}
          >
            {previewLoading || !previewData ? (
              <div className="loading">Loading learner preview...</div>
            ) : (
              <div className="stack">
                <div style={{ display: "flex", justifyContent: "space-between", gap: 12 }}>
                  <div>
                    <h3 style={{ margin: 0 }}>{previewData.learner_card.title}</h3>
                    <div className="table-sub">
                      {previewData.slug} · {previewData.content_type} · {previewData.cefr_level}
                    </div>
                  </div>
                  <div className="inline-actions">
                    <StatusPill tone={qaTone(previewData.qa_status)} label={previewData.qa_status} />
                    <StatusPill
                      tone={pubTone(previewData.publication_status)}
                      label={previewData.publication_status}
                    />
                  </div>
                </div>

                <div className="panel-inner">
                  <strong>Learner View</strong>
                  <div>{previewData.learner_card.prompt_en}</div>
                  {previewData.learner_card.ipa && (
                    <div className="table-sub">IPA: {previewData.learner_card.ipa}</div>
                  )}
                  {previewData.learner_card.prompt_vi && (
                    <div className="table-sub">VI: {previewData.learner_card.prompt_vi}</div>
                  )}
                  {Array.isArray(previewData.learner_card.options) && (
                    <div>
                      <strong>Options:</strong>{" "}
                      {previewData.learner_card.options.map((o) => String(o)).join(" | ")}
                    </div>
                  )}
                  {previewData.learner_card.correct_answer !== undefined &&
                    previewData.learner_card.correct_answer !== null && (
                      <div>
                        <strong>Answer:</strong> {String(previewData.learner_card.correct_answer)}
                      </div>
                    )}
                  {previewData.learner_card.sample_response && (
                    <div>
                      <strong>Sample Response:</strong>{" "}
                      {previewData.learner_card.sample_response}
                    </div>
                  )}
                  {previewData.learner_card.passage && (
                    <div className="table-sub">
                      <strong>Passage:</strong> {previewData.learner_card.passage}
                    </div>
                  )}
                </div>

                <div className="panel-inner">
                  <div style={{ display: "flex", justifyContent: "space-between" }}>
                    <strong>Provenance Verification</strong>
                    <StatusPill
                      tone={previewData.provenance.provenance_complete ? "success" : "danger"}
                      label={
                        previewData.provenance.provenance_complete
                          ? "Provenance Complete"
                          : "Incomplete Provenance"
                      }
                    />
                  </div>
                  {previewData.provenance.provenance_error && (
                    <div className="form-error">{previewData.provenance.provenance_error}</div>
                  )}
                  <div className="table-sub">
                    Source: {JSON.stringify(previewData.provenance.source_attribution)}
                  </div>
                  <div className="table-sub">
                    License: {JSON.stringify(previewData.provenance.license_provenance)}
                  </div>
                </div>

                <label style={{ display: "flex", flexDirection: "column", gap: 6 }}>
                  <span className="table-meta">Review Notes (optional)</span>
                  <input
                    value={reviewNotes}
                    onChange={(e) => setReviewNotes(e.target.value)}
                    placeholder="Add editorial notes for audit log..."
                  />
                </label>

                <div className="inline-actions" style={{ justifyContent: "space-between", flexWrap: "wrap" }}>
                  <div className="inline-actions" style={{ flexWrap: "wrap" }}>
                    <button
                      type="button"
                      className="btn-secondary"
                      disabled={reviewing || previewData.qa_status === "VERIFIED"}
                      onClick={() => void handleReviewAction(previewData.id, "approve", reviewNotes)}
                    >
                      <CheckCircle size={14} /> Approve (VERIFIED)
                    </button>
                    {previewData.publication_status !== "PUBLISHED" ? (
                      <button
                        type="button"
                        className="btn-primary"
                        disabled={
                          reviewing ||
                          previewData.qa_status !== "VERIFIED" ||
                          !previewData.provenance.provenance_complete
                        }
                        onClick={() =>
                          void handleReviewAction(previewData.id, "publish", reviewNotes)
                        }
                      >
                        Publish to Learners
                      </button>
                    ) : (
                      <button
                        type="button"
                        className="btn-secondary"
                        disabled={reviewing}
                        onClick={() =>
                          void handleReviewAction(previewData.id, "unpublish", reviewNotes)
                        }
                      >
                        Unpublish
                      </button>
                    )}
                    <button
                      type="button"
                      className="ghost-button small danger"
                      disabled={reviewing}
                      onClick={() => void handleReviewAction(previewData.id, "reject", reviewNotes)}
                    >
                      <XCircle size={14} /> Reject
                    </button>
                  </div>
                  <button
                    type="button"
                    className="btn-secondary"
                    onClick={() => setPreviewData(null)}
                  >
                    Close
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Bulk Import Modal */}
      {showBulkModal && (
        <div className="modal-overlay" onClick={() => setShowBulkModal(false)}>
          <div
            className="modal-content"
            style={{ maxWidth: 720 }}
            onClick={(e) => e.stopPropagation()}
          >
            <h3>Bulk Import Content Bank (Dry-run & Deduplication)</h3>
            {bulkError && <div className="form-error">{bulkError}</div>}
            <div className="stack">
              <div className="inline-actions" style={{ justifyContent: "space-between", flexWrap: "wrap" }}>
                <label className="btn-secondary" style={{ cursor: "pointer" }}>
                  <FileUp size={14} /> Choose JSON File
                  <input
                    type="file"
                    accept=".json,application/json"
                    onChange={handleBulkFileChange}
                    style={{ display: "none" }}
                  />
                </label>
                <label className="checkbox" style={{ flexDirection: "row" }}>
                  <input
                    type="checkbox"
                    checked={bulkDryRun}
                    onChange={(e) => setBulkDryRun(e.target.checked)}
                  />
                  Dry-run preview only (write nothing to DB)
                </label>
              </div>

              <label>
                JSON Payload (`[...]` or `{"{ items: [...] }"}`)
                <textarea
                  rows={8}
                  value={bulkJsonText}
                  onChange={(e) => setBulkJsonText(e.target.value)}
                  placeholder='[{"content_type":"grammar","cefr_level":"A1","title":"Be Verb","prompt_en":"She ___ a student.","source_attribution":{"primary_source":"CEFR"},"license_provenance":{"license":"LexiLingo Original","redistribution_safe":true}}]'
                />
              </label>

              {bulkResult && (
                <div className="panel-inner">
                  <div className="inline-actions" style={{ flexWrap: "wrap" }}>
                    <StatusPill
                      tone={bulkResult.dry_run ? "warning" : "success"}
                      label={bulkResult.dry_run ? "DRY RUN PREVIEW" : "COMMITTED"}
                    />
                    <span className="table-meta">
                      Submitted: {bulkResult.total_submitted} · Valid: {bulkResult.valid_count} ·
                      Created: {bulkResult.created_count} · Exact Dups: {bulkResult.duplicate_count} ·
                      Near-Dups: {bulkResult.near_duplicate_count} · Errors: {bulkResult.error_count}
                    </span>
                  </div>
                  {bulkResult.errors.length > 0 && (
                    <div className="form-error">
                      <strong>Validation / Provenance Errors:</strong>
                      <ul style={{ margin: "4px 0 0", paddingLeft: 18 }}>
                        {bulkResult.errors.slice(0, 8).map((err) => (
                          <li key={`err-${err.index}`}>
                            Row #{err.index} ({err.slug || "no-slug"}): {err.error}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                  {(bulkResult.duplicates.length > 0 || bulkResult.near_duplicates.length > 0) && (
                    <div className="table-sub">
                      Skipped duplicates:{" "}
                      {[...bulkResult.duplicates, ...bulkResult.near_duplicates]
                        .slice(0, 6)
                        .map((d) => `${d.slug || d.index} (${d.reason})`)
                        .join("; ")}
                    </div>
                  )}
                </div>
              )}

              <div className="inline-actions" style={{ justifyContent: "flex-end" }}>
                <button
                  type="button"
                  className="btn-secondary"
                  onClick={() => setShowBulkModal(false)}
                  disabled={bulkRunning}
                >
                  Close
                </button>
                <button
                  type="button"
                  className={bulkDryRun ? "btn-secondary" : "btn-primary"}
                  disabled={bulkRunning}
                  onClick={() => void handleRunBulkImport()}
                >
                  {bulkRunning
                    ? "Running..."
                    : bulkDryRun
                      ? "Run Dry-Run Check"
                      : "Commit Import as Drafts"}
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
