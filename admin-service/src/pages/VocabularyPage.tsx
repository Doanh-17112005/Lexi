import React, { useEffect, useState, useRef } from "react";
import { DataTable } from "../components/DataTable";
import { SectionHeader } from "../components/SectionHeader";
import { EmptyState } from "../components/EmptyState";
import { StatusPill } from "../components/StatusPill";
import {
  listVocabulary,
  listAdminVocabularyRich,
  listStagingCatalog,
  getVocabularyStagingSummary,
  createAdminVocabularyRich,
  updateAdminVocabularyRich,
  reviewVocabularyItem,
  deleteVocabulary,
  bulkImportVocabulary,
  type VocabItem,
  type StagingVocabularyRecord,
  type VocabularyStagingSummary,
  type CommonMistakeNote,
} from "../lib/adminApi";
import { useI18n } from "../lib/i18n";
import { downloadCSV } from "../lib/csvExport";

const MAX_UPLOAD_BYTES = 5 * 1024 * 1024;

const POS_OPTIONS = [
  "noun",
  "verb",
  "adjective",
  "adverb",
  "pronoun",
  "preposition",
  "conjunction",
  "interjection",
  "phrase",
];
const LEVEL_OPTIONS = ["A1", "A2", "B1", "B2", "C1", "C2"];
const TOPIC_OPTIONS = ["general", "travel", "business", "daily", "science", "technology"];
const QA_STATUS_OPTIONS = ["NEEDS_REVIEW", "VERIFIED", "UNREVIEWED"];
const PUB_STATUS_OPTIONS = ["PUBLISHED", "DRAFT", "QUARANTINED"];
const AUDIT_STATUS_OPTIONS = ["CONFIRMED_SOURCE", "CONFLICT", "BLOCKED"];
const PAGE_SIZE = 100;

const levelColor: Record<string, "info" | "success" | "warning" | "danger"> = {
  A1: "info",
  A2: "info",
  B1: "success",
  B2: "success",
  C1: "warning",
  C2: "danger",
};

const qaTone: Record<string, "success" | "warning" | "neutral"> = {
  VERIFIED: "success",
  NEEDS_REVIEW: "warning",
  UNREVIEWED: "neutral",
};

const pubTone: Record<string, "success" | "warning" | "danger" | "neutral"> = {
  PUBLISHED: "success",
  DRAFT: "warning",
  QUARANTINED: "danger",
};

const auditTone: Record<string, "success" | "warning" | "danger" | "neutral"> = {
  CONFIRMED_SOURCE: "success",
  CONFLICT: "warning",
  BLOCKED: "danger",
};

const formatAttribution = (value: unknown): string => {
  if (!value) return "—";
  if (typeof value === "string") return value;
  if (typeof value === "object") {
    const obj = value as Record<string, unknown>;
    return (
      String(
        obj.primary_source ||
          obj.source_name ||
          obj.license ||
          obj.reference ||
          ""
      ).trim() || JSON.stringify(obj)
    );
  }
  return String(value);
};

const getViMeaning = (item: Pick<VocabItem, "vietnamese_meaning" | "translation">): string => {
  if (item.vietnamese_meaning && item.vietnamese_meaning.trim()) {
    return item.vietnamese_meaning.trim();
  }
  if (!item.translation) return "";
  if (typeof item.translation === "string") return item.translation;
  return String(item.translation.vi || "");
};

const formatCommonMistakesText = (mistakes?: Array<CommonMistakeNote | string>): string => {
  if (!mistakes || mistakes.length === 0) return "";
  return mistakes
    .map((m) => {
      if (typeof m === "string") return m;
      const base = `${m.mistake || ""} => ${m.correction || ""}`.trim();
      return m.explanation_vi ? `${base} | ${m.explanation_vi}` : base;
    })
    .join("\n");
};

const parseCommonMistakesText = (raw: string): CommonMistakeNote[] =>
  raw
    .split("\n")
    .map((line) => line.trim())
    .filter(Boolean)
    .map((line) => {
      const [pairPart, explanationPart = ""] = line.split("|").map((s) => s.trim());
      const [mistakePart, correctionPart = ""] = pairPart.split("=>").map((s) => s.trim());
      return {
        mistake: mistakePart || pairPart,
        correction: correctionPart || mistakePart || pairPart,
        explanation_vi: explanationPart,
      };
    });

type ViewTab = "db" | "staging";

export const VocabularyPage = () => {
  const { t } = useI18n();
  const [activeTab, setActiveTab] = useState<ViewTab>("db");
  const [summary, setSummary] = useState<VocabularyStagingSummary | null>(null);
  const [items, setItems] = useState<VocabItem[]>([]);
  const [dbTotal, setDbTotal] = useState(0);
  const [stagingItems, setStagingItems] = useState<StagingVocabularyRecord[]>([]);
  const [stagingTotal, setStagingTotal] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [actionSuccess, setActionSuccess] = useState<string | null>(null);

  const [search, setSearch] = useState("");
  const [levelFilter, setLevelFilter] = useState("");
  const [topicFilter, setTopicFilter] = useState("");
  const [qaFilter, setQaFilter] = useState("");
  const [pubFilter, setPubFilter] = useState("");
  const [auditFilter, setAuditFilter] = useState("");
  const [incompleteOnly, setIncompleteOnly] = useState(false);
  const [page, setPage] = useState(0);

  // Create/Edit Rich Form Modal
  const [showForm, setShowForm] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const [form, setForm] = useState({
    word: "",
    lemma: "",
    inflections: "",
    definition: "",
    vietnamese_meaning: "",
    part_of_speech: "noun",
    ipa: "",
    cefr_level: "A1",
    examples_en: "",
    examples_vi: "",
    collocations: "",
    common_mistakes: "",
    topics: ["general"] as string[],
    source_reference: "",
    license_provenance:
      "Original LexiLingo authored definitions & examples; CEFR aligned with public descriptors",
    audit_status: "CONFIRMED_SOURCE" as "CONFIRMED_SOURCE" | "CONFLICT" | "BLOCKED",
  });

  // Lexical Detail & QA Review Modal
  const [inspectItem, setInspectItem] = useState<VocabItem | null>(null);
  const [inspectStaging, setInspectStaging] = useState<StagingVocabularyRecord | null>(null);
  const [qaReviewForm, setQaReviewForm] = useState({
    source_reference: "",
    license_provenance: "",
    review_notes: "",
    resolve_audit_conflict: false,
  });
  const [reviewing, setReviewing] = useState(false);

  // Bulk import
  const [importResult, setImportResult] = useState<{
    created: number;
    skipped: number;
    errors: string[];
  } | null>(null);
  const [importing, setImporting] = useState(false);
  const fileRef = useRef<HTMLInputElement>(null);

  const resetForm = () => {
    setForm({
      word: "",
      lemma: "",
      inflections: "",
      definition: "",
      vietnamese_meaning: "",
      part_of_speech: "noun",
      ipa: "",
      cefr_level: "A1",
      examples_en: "",
      examples_vi: "",
      collocations: "",
      common_mistakes: "",
      topics: ["general"],
      source_reference: "",
      license_provenance:
        "Original LexiLingo authored definitions & examples; CEFR aligned with public descriptors",
      audit_status: "CONFIRMED_SOURCE",
    });
    setEditingId(null);
  };

  const loadSummary = async () => {
    try {
      const res = await getVocabularyStagingSummary();
      if (res.data) setSummary(res.data);
    } catch {
      // Optional summary endpoint fallback if older backend is running
    }
  };

  const loadItems = async (targetPage = page) => {
    setLoading(true);
    setError(null);
    try {
      if (activeTab === "db") {
        try {
          const res = await listAdminVocabularyRich(PAGE_SIZE, targetPage * PAGE_SIZE, {
            search,
            difficulty_level: levelFilter || undefined,
            topic: topicFilter || undefined,
            qa_status: qaFilter || undefined,
            publication_status: pubFilter || undefined,
            audit_status: auditFilter || undefined,
            incomplete_only: incompleteOnly,
          });
          const payload = res.data;
          setItems(payload?.items || []);
          setDbTotal(payload?.total ?? payload?.items?.length ?? 0);
        } catch {
          // Graceful fallback to legacy /admin/vocabulary endpoint
          const legacyRes = await listVocabulary(PAGE_SIZE, targetPage * PAGE_SIZE, {
            search,
            difficulty_level: levelFilter || undefined,
            topic: topicFilter || undefined,
            qa_status: qaFilter || undefined,
          });
          const list = legacyRes.data || [];
          setItems(list);
          setDbTotal(list.length);
        }
      } else {
        const res = await listStagingCatalog(PAGE_SIZE, targetPage * PAGE_SIZE, {
          search,
          cefr_level: levelFilter || undefined,
          audit_status: auditFilter || undefined,
          topic: topicFilter || undefined,
        });
        setStagingItems(res.data?.items || []);
        setStagingTotal(res.data?.total ?? 0);
      }
    } catch (err: any) {
      setError(err?.message || t.vocabulary.loadFailed);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadSummary();
  }, []);

  useEffect(() => {
    void loadItems(page);
  }, [activeTab, page, levelFilter, topicFilter, qaFilter, pubFilter, auditFilter, incompleteOnly]);

  const handleEdit = (item: VocabItem) => {
    setEditingId(item.id);
    const exEn =
      item.examples_en && item.examples_en.length > 0
        ? item.examples_en
        : Array.isArray(item.translation?.examples)
          ? item.translation?.examples
          : [];
    const exVi = item.examples_vi || [];
    setForm({
      word: item.word,
      lemma: item.lemma || item.word,
      inflections: (item.inflections || []).join(", "),
      definition: item.definition || "",
      vietnamese_meaning: getViMeaning(item),
      part_of_speech: item.part_of_speech || "noun",
      ipa: item.ipa || item.pronunciation || "",
      cefr_level: item.cefr_level || item.difficulty_level || "A1",
      examples_en: exEn.join("\n"),
      examples_vi: exVi.join("\n"),
      collocations: (item.collocations || []).join(", "),
      common_mistakes: formatCommonMistakesText(item.common_mistakes),
      topics: item.topics && item.topics.length > 0 ? item.topics : ["general"],
      source_reference:
        item.source_reference ||
        (typeof item.source_attribution === "string"
          ? item.source_attribution
          : formatAttribution(item.source_attribution) === "—"
            ? ""
            : formatAttribution(item.source_attribution)),
      license_provenance:
        formatAttribution(item.license_provenance) === "—"
          ? "Original LexiLingo authored definitions & examples; CEFR aligned with public descriptors"
          : formatAttribution(item.license_provenance),
      audit_status:
        (item.audit_status as "CONFIRMED_SOURCE" | "CONFLICT" | "BLOCKED") ||
        "CONFIRMED_SOURCE",
    });
    setShowForm(true);
  };

  const openInspectDbItem = (item: VocabItem) => {
    setInspectStaging(null);
    setInspectItem(item);
    setQaReviewForm({
      source_reference: item.source_reference || "",
      license_provenance:
        formatAttribution(item.license_provenance) === "—"
          ? ""
          : formatAttribution(item.license_provenance),
      review_notes: item.review_notes || "",
      resolve_audit_conflict: false,
    });
  };

  const toggleFormTopic = (topic: string) => {
    setForm((prev) => {
      const exists = prev.topics.includes(topic);
      const next = exists ? prev.topics.filter((x) => x !== topic) : [...prev.topics, topic];
      return { ...prev, topics: next.length > 0 ? next : ["general"] };
    });
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setError(null);
    setActionSuccess(null);

    const payload = {
      word: form.word.trim(),
      lemma: (form.lemma || form.word).trim().toLowerCase(),
      inflections: form.inflections
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean),
      definition: form.definition.trim(),
      vietnamese_meaning: form.vietnamese_meaning.trim(),
      part_of_speech: form.part_of_speech,
      ipa: form.ipa.trim() || undefined,
      cefr_level: form.cefr_level,
      examples_en: form.examples_en
        .split("\n")
        .map((s) => s.trim())
        .filter(Boolean),
      examples_vi: form.examples_vi
        .split("\n")
        .map((s) => s.trim())
        .filter(Boolean),
      collocations: form.collocations
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean),
      common_mistakes: parseCommonMistakesText(form.common_mistakes),
      topic_tags: form.topics,
      source_reference: form.source_reference.trim() || undefined,
      source_attribution: form.source_reference.trim()
        ? { primary_source: form.source_reference.trim() }
        : undefined,
      license_provenance: form.license_provenance.trim()
        ? { license: form.license_provenance.trim(), redistribution_safe: true }
        : undefined,
      audit_status: form.audit_status,
    };

    try {
      if (editingId) {
        await updateAdminVocabularyRich(editingId, payload);
        setActionSuccess(`Đã cập nhật "${payload.word}" (giữ nguyên cổng kiểm duyệt QA).`);
      } else {
        await createAdminVocabularyRich(payload);
        setActionSuccess(
          `Đã tạo "${payload.word}" ở trạng thái DRAFT / NEEDS_REVIEW (cần QA duyệt trước khi xuất bản).`
        );
      }
      resetForm();
      setShowForm(false);
      await Promise.all([loadItems(page), loadSummary()]);
    } catch (err: any) {
      setError(err?.message || t.common.saveFailed);
    } finally {
      setSaving(false);
    }
  };

  const handleQaAction = async (action: "approve" | "request_changes" | "quarantine") => {
    if (!inspectItem) return;
    setReviewing(true);
    setError(null);
    setActionSuccess(null);
    try {
      const res = await reviewVocabularyItem(inspectItem.id, {
        action,
        source_reference: qaReviewForm.source_reference.trim() || undefined,
        license_provenance: qaReviewForm.license_provenance.trim()
          ? { license: qaReviewForm.license_provenance.trim(), redistribution_safe: true }
          : undefined,
        review_notes: qaReviewForm.review_notes.trim() || undefined,
        resolve_audit_conflict: qaReviewForm.resolve_audit_conflict,
      });
      if (res.data) {
        setInspectItem(res.data.item);
        setActionSuccess(res.data.message);
      }
      await Promise.all([loadItems(page), loadSummary()]);
    } catch (err: any) {
      setError(err?.message || "Không thể cập nhật trạng thái QA");
    } finally {
      setReviewing(false);
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm(t.vocabulary.deleteWord)) return;
    try {
      await deleteVocabulary(id);
      await Promise.all([loadItems(page), loadSummary()]);
    } catch (err: any) {
      setError(err?.message || t.common.deleteFailed);
    }
  };

  const handleBulkImport = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    if (file.size > MAX_UPLOAD_BYTES) {
      setError("File vượt quá 5 MB.");
      if (fileRef.current) fileRef.current.value = "";
      return;
    }
    setImporting(true);
    setError(null);
    setImportResult(null);
    try {
      const res = await bulkImportVocabulary(file);
      setImportResult(res.data || null);
      await Promise.all([loadItems(page), loadSummary()]);
    } catch (err: any) {
      setError(err?.message || "Import thất bại");
    } finally {
      setImporting(false);
      if (fileRef.current) fileRef.current.value = "";
    }
  };

  const handleExport = () => {
    downloadCSV(
      "vocabulary.csv",
      [
        "word",
        "lemma",
        "definition",
        "vietnamese_meaning",
        "part_of_speech",
        "ipa",
        "cefr_level",
        "topics",
        "qa_status",
        "publication_status",
        "audit_status",
        "source_reference",
      ],
      items.map((v) => [
        v.word,
        v.lemma || v.word,
        v.definition || "",
        getViMeaning(v),
        v.part_of_speech,
        v.ipa || v.pronunciation || "",
        v.cefr_level || v.difficulty_level,
        (v.topics || []).join(","),
        v.qa_status || "UNREVIEWED",
        v.publication_status || v.publication_state || "PUBLISHED",
        v.audit_status || "",
        v.source_reference || "",
      ])
    );
  };

  const filteredDb = search
    ? items.filter(
        (v) =>
          v.word.toLowerCase().includes(search.toLowerCase()) ||
          (v.definition || "").toLowerCase().includes(search.toLowerCase()) ||
          getViMeaning(v).toLowerCase().includes(search.toLowerCase())
      )
    : items;

  const filteredStaging = search
    ? stagingItems.filter(
        (v) =>
          v.word.toLowerCase().includes(search.toLowerCase()) ||
          v.definition.toLowerCase().includes(search.toLowerCase()) ||
          v.vietnamese_meaning.toLowerCase().includes(search.toLowerCase())
      )
    : stagingItems;

  return (
    <div className="stack">
      <SectionHeader
        title={t.vocabulary.title}
        description={
          activeTab === "db"
            ? `${dbTotal} từ trong DB • Cổng kiểm duyệt QA & nguồn xuất bản`
            : `${stagingTotal} bản ghi trong Staging Catalog (mục tiêu ${(summary?.target_verified_count ?? 7000).toLocaleString()} từ đã xác minh)`
        }
      />

      {summary && (
        <div
          className="panel"
          style={{
            padding: "14px 16px",
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(170px, 1fr))",
            gap: 12,
          }}
        >
          <div>
            <div className="table-meta">Live DB Published</div>
            <div className="table-title" style={{ fontSize: 20 }}>
              {summary.live_db.by_publication_status.PUBLISHED ?? 0} / {summary.live_db.total}
            </div>
            <div className="table-sub">
              Mục tiêu: {summary.target_verified_count.toLocaleString()} ({summary.verified_progress_pct}%)
            </div>
          </div>
          <div>
            <div className="table-meta">DB Draft / Quarantine</div>
            <div className="table-title" style={{ fontSize: 20 }}>
              {summary.live_db.by_publication_status.DRAFT ?? 0} Draft •{" "}
              {summary.live_db.by_publication_status.QUARANTINED ?? 0} Blocked
            </div>
            <div className="table-sub">
              Thiếu trường chuẩn: {summary.live_db.incomplete_count}
            </div>
          </div>
          <div>
            <div className="table-meta">Curated Staging Catalog</div>
            <div className="table-title" style={{ fontSize: 20 }}>
              {summary.staging_catalog.valid_count} hợp lệ
            </div>
            <div className="table-sub">
              {summary.staging_catalog.by_audit_status.CONFIRMED_SOURCE ?? 0} Confirmed •{" "}
              {summary.staging_catalog.by_audit_status.CONFLICT ?? 0} Conflict •{" "}
              {summary.staging_catalog.by_audit_status.BLOCKED ?? 0} Blocked
            </div>
          </div>
          <div>
            <div className="table-meta">Staging theo CEFR (A1–C2 / Mục tiêu 7,000)</div>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 4, marginTop: 4 }}>
              {LEVEL_OPTIONS.map((lvl) => {
                const stagedLvl = summary.staging_catalog.by_cefr[lvl]?.total ?? 0;
                const targetLvl = summary.cefr_targets?.[lvl];
                return (
                  <StatusPill
                    key={lvl}
                    tone={levelColor[lvl] || "info"}
                    label={
                      targetLvl
                        ? `${lvl}: ${stagedLvl}/${targetLvl.toLocaleString()}`
                        : `${lvl}: ${stagedLvl}`
                    }
                  />
                );
              })}
            </div>
          </div>
        </div>
      )}

      {error && <div className="form-error">{error}</div>}
      {actionSuccess && (
        <div
          className="panel"
          style={{ padding: "10px 14px", background: "#f0fdf4", color: "#166534" }}
        >
          {actionSuccess}
        </div>
      )}

      {importResult && (
        <div className="panel" style={{ padding: "12px 16px", background: "#f0fdf4" }}>
          <strong>Import hoàn tất:</strong> {importResult.created} tạo mới, {importResult.skipped} bỏ qua
          {importResult.errors.length > 0 && (
            <ul style={{ margin: "4px 0 0", paddingLeft: 20, color: "#b91c1c" }}>
              {importResult.errors.slice(0, 5).map((e, i) => (
                <li key={i}>{e}</li>
              ))}
            </ul>
          )}
        </div>
      )}

      <div className="panel filter-panel">
        <div className="filter-bar" style={{ marginBottom: 8 }}>
          <button
            type="button"
            className={activeTab === "db" ? "primary-button small" : "ghost-button small"}
            onClick={() => {
              setPage(0);
              setActiveTab("db");
            }}
          >
            Kho từ vựng DB ({summary?.live_db.total ?? dbTotal})
          </button>
          <button
            type="button"
            className={activeTab === "staging" ? "primary-button small" : "ghost-button small"}
            onClick={() => {
              setPage(0);
              setActiveTab("staging");
            }}
          >
            Staging Catalog ({summary?.staging_catalog.valid_count ?? stagingTotal})
          </button>
        </div>

        <div className="filter-bar">
          <input
            className="search-input"
            placeholder={t.vocabulary.searchPlaceholder}
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === "Enter") {
                setPage(0);
                void loadItems(0);
              }
            }}
          />
          <select
            className="filter-select"
            aria-label="Lọc cấp độ CEFR"
            value={levelFilter}
            onChange={(e) => {
              setPage(0);
              setLevelFilter(e.target.value);
            }}
          >
            <option value="">Tất cả CEFR</option>
            {LEVEL_OPTIONS.map((l) => (
              <option key={l} value={l}>
                {l}
              </option>
            ))}
          </select>
          <select
            className="filter-select"
            aria-label="Lọc chủ đề"
            value={topicFilter}
            onChange={(e) => {
              setPage(0);
              setTopicFilter(e.target.value);
            }}
          >
            <option value="">Tất cả chủ đề</option>
            {TOPIC_OPTIONS.map((topic) => (
              <option key={topic} value={topic}>
                {topic}
              </option>
            ))}
          </select>
          {activeTab === "db" && (
            <>
              <select
                className="filter-select"
                aria-label="Lọc trạng thái QA"
                value={qaFilter}
                onChange={(e) => {
                  setPage(0);
                  setQaFilter(e.target.value);
                }}
              >
                <option value="">Tất cả QA</option>
                {QA_STATUS_OPTIONS.map((qa) => (
                  <option key={qa} value={qa}>
                    {qa}
                  </option>
                ))}
              </select>
              <select
                className="filter-select"
                aria-label="Lọc trạng thái xuất bản"
                value={pubFilter}
                onChange={(e) => {
                  setPage(0);
                  setPubFilter(e.target.value);
                }}
              >
                <option value="">Tất cả xuất bản</option>
                {PUB_STATUS_OPTIONS.map((p) => (
                  <option key={p} value={p}>
                    {p}
                  </option>
                ))}
              </select>
            </>
          )}
          <select
            className="filter-select"
            aria-label="Lọc audit nguồn"
            value={auditFilter}
            onChange={(e) => {
              setPage(0);
              setAuditFilter(e.target.value);
            }}
          >
            <option value="">Tất cả Audit nguồn</option>
            {AUDIT_STATUS_OPTIONS.map((a) => (
              <option key={a} value={a}>
                {a}
              </option>
            ))}
          </select>
          {activeTab === "db" && (
            <label style={{ display: "inline-flex", alignItems: "center", gap: 6, fontSize: 13 }}>
              <input
                type="checkbox"
                checked={incompleteOnly}
                onChange={(e) => {
                  setPage(0);
                  setIncompleteOnly(e.target.checked);
                }}
              />
              Chỉ từ thiếu dữ liệu
            </label>
          )}
          <input
            type="file"
            accept=".csv,.pdf"
            ref={fileRef}
            onChange={handleBulkImport}
            style={{ display: "none" }}
          />
          <button
            type="button"
            className="ghost-button"
            onClick={() => {
              setPage(0);
              void loadItems(0);
            }}
          >
            Tìm
          </button>
          {activeTab === "db" && (
            <>
              <button
                type="button"
                className="ghost-button"
                onClick={() => fileRef.current?.click()}
                disabled={importing}
              >
                {importing ? "Đang import..." : "Import CSV/PDF"}
              </button>
              <button
                type="button"
                className="ghost-button"
                onClick={handleExport}
                disabled={items.length === 0}
              >
                Export CSV
              </button>
              <button
                type="button"
                className="primary-button"
                onClick={() => {
                  resetForm();
                  setShowForm(true);
                }}
              >
                {t.vocabulary.createWord}
              </button>
            </>
          )}
        </div>
      </div>

      <div className="panel">
        {loading ? (
          <div className="loading">{t.common.loading}</div>
        ) : activeTab === "db" ? (
          filteredDb.length === 0 ? (
            <EmptyState title={t.vocabulary.noWords} description={t.vocabulary.noWordsDesc} />
          ) : (
            <DataTable
              columns={[
                {
                  header: t.vocabulary.word,
                  render: (row) => (
                    <div>
                      <div className="table-title">
                        {row.word}{" "}
                        {row.lemma && row.lemma !== row.word ? (
                          <span className="table-sub">({row.lemma})</span>
                        ) : null}
                      </div>
                      <div className="table-sub">
                        {row.ipa || row.pronunciation || "Thiếu IPA"} • {row.part_of_speech}
                      </div>
                    </div>
                  ),
                },
                {
                  header: "Định nghĩa & Nghĩa Việt",
                  render: (row) => (
                    <div>
                      <div>{row.definition || "—"}</div>
                      <div className="table-sub">{getViMeaning(row) || "Thiếu nghĩa Việt"}</div>
                    </div>
                  ),
                },
                {
                  header: "Level",
                  render: (row) => (
                    <StatusPill
                      tone={levelColor[row.difficulty_level] || "info"}
                      label={row.difficulty_level || "A1"}
                    />
                  ),
                  align: "center",
                },
                {
                  header: "Ngữ liệu & Nguồn",
                  render: (row) => (
                    <div>
                      <div className="table-meta">
                        {(row.examples_en || []).length} ví dụ • {(row.collocations || []).length} cụm từ •{" "}
                        {(row.common_mistakes || []).length} lỗi hay gặp
                      </div>
                      <div className="table-sub">
                        {row.source_reference || formatAttribution(row.source_attribution)}
                      </div>
                    </div>
                  ),
                },
                {
                  header: "QA / Xuất bản / Cảnh báo",
                  render: (row) => {
                    const qa = row.qa_status || "UNREVIEWED";
                    const pub = row.publication_status || row.publication_state || "PUBLISHED";
                    const warnCount = row.validation_errors?.length ?? 0;
                    return (
                      <div style={{ display: "flex", flexWrap: "wrap", gap: 4, justifyContent: "center" }}>
                        <StatusPill tone={qaTone[qa] || "neutral"} label={qa} />
                        <StatusPill tone={pubTone[pub] || "neutral"} label={pub} />
                        {row.audit_status && (
                          <StatusPill
                            tone={auditTone[row.audit_status] || "neutral"}
                            label={row.audit_status}
                          />
                        )}
                        {warnCount > 0 && (
                          <StatusPill tone="warning" label={`Thiếu ${warnCount} mục`} />
                        )}
                      </div>
                    );
                  },
                  align: "center",
                },
                {
                  header: t.common.actions,
                  render: (row) => (
                    <div className="table-actions">
                      <button
                        type="button"
                        className="ghost-button small"
                        onClick={() => openInspectDbItem(row)}
                      >
                        Chi tiết / QA
                      </button>
                      <button
                        type="button"
                        className="ghost-button small"
                        onClick={() => handleEdit(row)}
                      >
                        {t.common.edit}
                      </button>
                      <button
                        type="button"
                        className="ghost-button small danger"
                        onClick={() => handleDelete(row.id)}
                      >
                        {t.common.delete}
                      </button>
                    </div>
                  ),
                  align: "right",
                },
              ]}
              rows={filteredDb}
            />
          )
        ) : filteredStaging.length === 0 ? (
          <EmptyState title="Không có bản ghi Staging phù hợp" description="Thử đổi bộ lọc CEFR/Audit/Chủ đề." />
        ) : (
          <DataTable
            columns={[
              {
                header: "Từ vựng",
                render: (row) => (
                  <div>
                    <div className="table-title">{row.word}</div>
                    <div className="table-sub">
                      {row.ipa} • {row.part_of_speech} • lemma: {row.lemma}
                    </div>
                  </div>
                ),
              },
              {
                header: "Định nghĩa & Nghĩa Việt",
                render: (row) => (
                  <div>
                    <div>{row.definition}</div>
                    <div className="table-sub">{row.vietnamese_meaning}</div>
                  </div>
                ),
              },
              {
                header: "CEFR",
                render: (row) => (
                  <StatusPill
                    tone={levelColor[row.cefr_level] || "info"}
                    label={row.cefr_level}
                  />
                ),
                align: "center",
              },
              {
                header: "Trạng thái Staging & Audit",
                render: (row) => (
                  <div style={{ display: "flex", flexWrap: "wrap", gap: 4, justifyContent: "center" }}>
                    <StatusPill tone="warning" label={row.qa_status} />
                    <StatusPill tone="warning" label={row.publication_status} />
                    <StatusPill
                      tone={auditTone[row.audit_status] || "neutral"}
                      label={row.audit_status}
                    />
                  </div>
                ),
                align: "center",
              },
              {
                header: t.common.actions,
                render: (row) => (
                  <div className="table-actions">
                    <button
                      type="button"
                      className="ghost-button small"
                      onClick={() => {
                        setInspectItem(null);
                        setInspectStaging(row);
                      }}
                    >
                      Xem chi tiết
                    </button>
                  </div>
                ),
                align: "right",
              },
            ]}
            rows={filteredStaging}
          />
        )}
      </div>

      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <span className="table-meta">Trang {page + 1}</span>
        <div style={{ display: "flex", gap: 8 }}>
          <button
            type="button"
            className="ghost-button small"
            onClick={() => setPage((p) => Math.max(0, p - 1))}
            disabled={page === 0}
          >
            Trước
          </button>
          <button
            type="button"
            className="ghost-button small"
            onClick={() => setPage((p) => p + 1)}
            disabled={
              activeTab === "db" ? items.length < PAGE_SIZE : stagingItems.length < PAGE_SIZE
            }
          >
            Tiếp
          </button>
        </div>
      </div>

      {/* Lexical Detail & QA Review Modal */}
      {(inspectItem || inspectStaging) && (
        <div
          className="modal-overlay"
          role="dialog"
          aria-modal="true"
          onClick={() => {
            setInspectItem(null);
            setInspectStaging(null);
          }}
        >
          <div
            className="modal-content"
            onClick={(e) => e.stopPropagation()}
            style={{ maxWidth: 680, maxHeight: "88vh", overflowY: "auto" }}
          >
            {(() => {
              const target = inspectItem || inspectStaging!;
              const isDb = Boolean(inspectItem);
              const word = target.word;
              const lemma = target.lemma || word;
              const ipa = inspectItem ? inspectItem.ipa || inspectItem.pronunciation : inspectStaging?.ipa;
              const cefr = inspectItem
                ? inspectItem.cefr_level || inspectItem.difficulty_level
                : inspectStaging!.cefr_level;
              const vi = inspectItem ? getViMeaning(inspectItem) : inspectStaging!.vietnamese_meaning;
              const inflections = target.inflections || [];
              const senses = target.senses || [];
              const exEn = target.examples_en || [];
              const exVi = target.examples_vi || [];
              const collocations = target.collocations || [];
              const mistakes = target.common_mistakes || [];
              const valErrors = inspectItem?.validation_errors || [];

              return (
                <div className="stack">
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <div>
                      <h3 style={{ margin: 0 }}>
                        {word} <span className="table-sub">({ipa || "Thiếu IPA"})</span>
                      </h3>
                      <div className="table-sub">
                        Lemma: {lemma} • POS: {target.part_of_speech} • CEFR: {cefr}
                      </div>
                    </div>
                    <div style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                      <StatusPill
                        tone={qaTone[target.qa_status || "UNREVIEWED"] || "neutral"}
                        label={target.qa_status || "UNREVIEWED"}
                      />
                      <StatusPill
                        tone={
                          pubTone[
                            (inspectItem?.publication_status ||
                              inspectItem?.publication_state ||
                              inspectStaging?.publication_status ||
                              "DRAFT")
                          ] || "neutral"
                        }
                        label={
                          inspectItem?.publication_status ||
                          inspectItem?.publication_state ||
                          inspectStaging?.publication_status ||
                          "DRAFT"
                        }
                      />
                      {target.audit_status && (
                        <StatusPill
                          tone={auditTone[target.audit_status] || "neutral"}
                          label={target.audit_status}
                        />
                      )}
                    </div>
                  </div>

                  {valErrors.length > 0 && (
                    <div className="form-error">
                      <strong>Cảnh báo thiếu dữ liệu trước khi duyệt:</strong>
                      <ul style={{ margin: "4px 0 0", paddingLeft: 18 }}>
                        {valErrors.map((err, i) => (
                          <li key={i}>{err}</li>
                        ))}
                      </ul>
                    </div>
                  )}

                  <div>
                    <strong>Định nghĩa:</strong> {target.definition || "—"}
                    <br />
                    <strong>Nghĩa tiếng Việt:</strong> {vi || "—"}
                  </div>

                  <div>
                    <strong>Biến thể hình thái (Inflections):</strong>{" "}
                    {inflections.length > 0 ? inflections.join(", ") : "—"}
                  </div>

                  <div>
                    <strong>Senses ({senses.length}):</strong>
                    {senses.length === 0 ? (
                      <span className="table-sub"> —</span>
                    ) : (
                      <ul style={{ margin: "4px 0 0", paddingLeft: 18 }}>
                        {senses.map((s, idx) => (
                          <li key={idx}>
                            [{s.cefr_level || cefr}] {s.definition} — <em>{s.vietnamese_meaning}</em>
                          </li>
                        ))}
                      </ul>
                    )}
                  </div>

                  <div>
                    <strong>Ví dụ song ngữ (EN / VI):</strong>
                    {exEn.length === 0 ? (
                      <span className="table-sub"> —</span>
                    ) : (
                      <ul style={{ margin: "4px 0 0", paddingLeft: 18 }}>
                        {exEn.map((en, idx) => (
                          <li key={idx}>
                            <div>{en}</div>
                            {exVi[idx] && <div className="table-sub">{exVi[idx]}</div>}
                          </li>
                        ))}
                      </ul>
                    )}
                  </div>

                  <div>
                    <strong>Collocations:</strong>{" "}
                    {collocations.length > 0 ? collocations.join(" • ") : "—"}
                  </div>

                  <div>
                    <strong>Lỗi hay gặp (Common Mistakes):</strong>
                    {mistakes.length === 0 ? (
                      <span className="table-sub"> —</span>
                    ) : (
                      <ul style={{ margin: "4px 0 0", paddingLeft: 18 }}>
                        {mistakes.map((m, idx) =>
                          typeof m === "string" ? (
                            <li key={idx}>{m}</li>
                          ) : (
                            <li key={idx}>
                              <span style={{ color: "#b91c1c" }}>✗ {m.mistake}</span> →{" "}
                              <span style={{ color: "#15803d" }}>✓ {m.correction}</span>
                              {m.explanation_vi ? <div className="table-sub">{m.explanation_vi}</div> : null}
                            </li>
                          )
                        )}
                      </ul>
                    )}
                  </div>

                  <div>
                    <strong>Nguồn trích dẫn (Source Attribution):</strong>{" "}
                    {formatAttribution(target.source_attribution || target.source_reference)}
                    <br />
                    <strong>Bản quyền (License Provenance):</strong>{" "}
                    {formatAttribution(target.license_provenance)}
                  </div>

                  {isDb && inspectItem && (
                    <div className="panel" style={{ padding: 12 }}>
                      <strong>Cổng duyệt xuất bản (Human Editorial QA Gate)</strong>
                      <div className="form" style={{ marginTop: 8 }}>
                        <label>
                          Nguồn tham chiếu (bắt buộc trước khi VERIFIED)
                          <input
                            value={qaReviewForm.source_reference}
                            onChange={(e) =>
                              setQaReviewForm({ ...qaReviewForm, source_reference: e.target.value })
                            }
                            placeholder="VD: Oxford Learner's Dictionary B1 / Cambridge EVP"
                          />
                        </label>
                        <label>
                          License Provenance (bắt buộc trước khi VERIFIED)
                          <input
                            value={qaReviewForm.license_provenance}
                            onChange={(e) =>
                              setQaReviewForm({ ...qaReviewForm, license_provenance: e.target.value })
                            }
                            placeholder="Original LexiLingo authored / CC-BY-SA..."
                          />
                        </label>
                        <label>
                          Ghi chú kiểm duyệt (Review notes)
                          <input
                            value={qaReviewForm.review_notes}
                            onChange={(e) =>
                              setQaReviewForm({ ...qaReviewForm, review_notes: e.target.value })
                            }
                            placeholder="Ghi chú xác minh ngữ nghĩa / cấp độ..."
                          />
                        </label>
                        {inspectItem.audit_status === "CONFLICT" && (
                          <label style={{ display: "flex", gap: 8, alignItems: "center" }}>
                            <input
                              type="checkbox"
                              checked={qaReviewForm.resolve_audit_conflict}
                              onChange={(e) =>
                                setQaReviewForm({
                                  ...qaReviewForm,
                                  resolve_audit_conflict: e.target.checked,
                                })
                              }
                            />
                            Xác nhận đã đối chiếu xung đột giữa các từ điển (Resolve CONFLICT)
                          </label>
                        )}
                        <div style={{ display: "flex", gap: 8, flexWrap: "wrap", justifyContent: "flex-end" }}>
                          <button
                            type="button"
                            className="ghost-button small danger"
                            disabled={reviewing}
                            onClick={() => void handleQaAction("quarantine")}
                          >
                            Cách ly (Quarantine)
                          </button>
                          <button
                            type="button"
                            className="ghost-button small"
                            disabled={reviewing}
                            onClick={() => void handleQaAction("request_changes")}
                          >
                            Trả về Nháp (DRAFT)
                          </button>
                          <button
                            type="button"
                            className="primary-button small"
                            disabled={reviewing}
                            onClick={() => void handleQaAction("approve")}
                          >
                            {reviewing ? "Đang duyệt..." : "Duyệt & Xuất bản (VERIFIED)"}
                          </button>
                        </div>
                      </div>
                    </div>
                  )}

                  <div style={{ display: "flex", justifyContent: "flex-end" }}>
                    <button
                      type="button"
                      className="ghost-button"
                      onClick={() => {
                        setInspectItem(null);
                        setInspectStaging(null);
                      }}
                    >
                      {t.common.close}
                    </button>
                  </div>
                </div>
              );
            })()}
          </div>
        </div>
      )}

      {/* Rich Create/Edit Modal */}
      {showForm && (
        <div
          className="modal-overlay"
          role="dialog"
          aria-modal="true"
          onClick={() => setShowForm(false)}
        >
          <div
            className="modal-content"
            onClick={(e) => e.stopPropagation()}
            style={{ maxWidth: 620, maxHeight: "88vh", overflowY: "auto" }}
          >
            <h3>{editingId ? t.vocabulary.editWord : t.vocabulary.createNew}</h3>
            <form className="form" onSubmit={handleSave}>
              <div className="form-row">
                <label>
                  Từ (Word) *
                  <input
                    value={form.word}
                    onChange={(e) => setForm({ ...form, word: e.target.value })}
                    required
                  />
                </label>
                <label>
                  Từ gốc (Lemma)
                  <input
                    value={form.lemma}
                    onChange={(e) => setForm({ ...form, lemma: e.target.value })}
                    placeholder="Mặc định theo word"
                  />
                </label>
              </div>
              <div className="form-row">
                <label>
                  IPA *
                  <input
                    value={form.ipa}
                    onChange={(e) => setForm({ ...form, ipa: e.target.value })}
                    placeholder="/prəˌnʌnsiˈeɪʃn/"
                  />
                </label>
                <label>
                  Biến thể hình thái (cách bởi dấu phẩy)
                  <input
                    value={form.inflections}
                    onChange={(e) => setForm({ ...form, inflections: e.target.value })}
                    placeholder="runs, ran, running"
                  />
                </label>
              </div>
              <label>
                Định nghĩa tiếng Anh *
                <textarea
                  rows={2}
                  value={form.definition}
                  onChange={(e) => setForm({ ...form, definition: e.target.value })}
                  required
                />
              </label>
              <label>
                Nghĩa tiếng Việt *
                <input
                  value={form.vietnamese_meaning}
                  onChange={(e) => setForm({ ...form, vietnamese_meaning: e.target.value })}
                  required
                />
              </label>
              <div className="form-row">
                <label>
                  Loại từ
                  <select
                    value={form.part_of_speech}
                    onChange={(e) => setForm({ ...form, part_of_speech: e.target.value })}
                  >
                    {POS_OPTIONS.map((p) => (
                      <option key={p} value={p}>
                        {p}
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  Cấp độ CEFR
                  <select
                    value={form.cefr_level}
                    onChange={(e) => setForm({ ...form, cefr_level: e.target.value })}
                  >
                    {LEVEL_OPTIONS.map((l) => (
                      <option key={l} value={l}>
                        {l}
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  Audit nguồn
                  <select
                    value={form.audit_status}
                    onChange={(e) =>
                      setForm({
                        ...form,
                        audit_status: e.target.value as "CONFIRMED_SOURCE" | "CONFLICT" | "BLOCKED",
                      })
                    }
                  >
                    {AUDIT_STATUS_OPTIONS.map((a) => (
                      <option key={a} value={a}>
                        {a}
                      </option>
                    ))}
                  </select>
                </label>
              </div>
              <label>
                Ví dụ tiếng Anh (mỗi dòng 1 câu)
                <textarea
                  rows={2}
                  value={form.examples_en}
                  onChange={(e) => setForm({ ...form, examples_en: e.target.value })}
                />
              </label>
              <label>
                Dịch ví dụ tiếng Việt (mỗi dòng 1 câu tương ứng)
                <textarea
                  rows={2}
                  value={form.examples_vi}
                  onChange={(e) => setForm({ ...form, examples_vi: e.target.value })}
                />
              </label>
              <label>
                Collocations (cách bởi dấu phẩy)
                <input
                  value={form.collocations}
                  onChange={(e) => setForm({ ...form, collocations: e.target.value })}
                  placeholder="make a decision, reach a decision"
                />
              </label>
              <label>
                Lỗi hay gặp (`câu sai =&gt; câu đúng | giải thích`)
                <textarea
                  rows={2}
                  value={form.common_mistakes}
                  onChange={(e) => setForm({ ...form, common_mistakes: e.target.value })}
                  placeholder="do a decision => make a decision | Dùng make với decision"
                />
              </label>
              <div>
                <div style={{ fontSize: 13, fontWeight: 500, marginBottom: 6 }}>
                  Chủ đề (tối thiểu 1)
                </div>
                <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
                  {TOPIC_OPTIONS.map((topic) => {
                    const active = form.topics.includes(topic);
                    return (
                      <button
                        key={topic}
                        type="button"
                        className={active ? "primary-button small" : "ghost-button small"}
                        onClick={() => toggleFormTopic(topic)}
                      >
                        {topic}
                      </button>
                    );
                  })}
                </div>
              </div>
              <div className="form-row">
                <label>
                  Nguồn tham chiếu (Oxford / Cambridge...)
                  <input
                    value={form.source_reference}
                    onChange={(e) => setForm({ ...form, source_reference: e.target.value })}
                    placeholder="Cambridge Dictionary / CEFR-J"
                  />
                </label>
                <label>
                  License Provenance
                  <input
                    value={form.license_provenance}
                    onChange={(e) => setForm({ ...form, license_provenance: e.target.value })}
                  />
                </label>
              </div>
              <div style={{ display: "flex", gap: 8, justifyContent: "flex-end" }}>
                <button
                  className="ghost-button"
                  type="button"
                  onClick={() => setShowForm(false)}
                >
                  {t.common.cancel}
                </button>
                <button className="primary-button" type="submit" disabled={saving}>
                  {saving ? t.common.saving : editingId ? t.common.update : t.common.create}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
