import React, { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { SectionHeader } from "../components/SectionHeader";
import { StatCard } from "../components/StatCard";
import { DataTable } from "../components/DataTable";
import { StatusPill } from "../components/StatusPill";
import { EmptyState } from "../components/EmptyState";
import {
  getContentPerformance,
  getVocabEffectiveness,
  type ContentPerformance,
  type VocabEffectiveness,
} from "../lib/adminApi";
import {
  CONTENT_TYPE_LABELS,
  computeTopCoverageGaps,
  getContentBankCoverage,
  type ContentBankCoverageResponse,
  type ContentBankType,
} from "../lib/contentBankApi";

export const ContentAnalyticsPage = () => {
  const [perf, setPerf] = useState<ContentPerformance | null>(null);
  const [vocab, setVocab] = useState<VocabEffectiveness | null>(null);
  const [coverage, setCoverage] = useState<ContentBankCoverageResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setLoading(true);
    setError(null);
    Promise.allSettled([
      getContentPerformance(),
      getVocabEffectiveness(),
      getContentBankCoverage(),
    ])
      .then(([perfRes, vocabRes, covRes]) => {
        if (perfRes.status === "fulfilled") setPerf(perfRes.value.data || null);
        if (vocabRes.status === "fulfilled") setVocab(vocabRes.value.data || null);
        if (covRes.status === "fulfilled") setCoverage(covRes.value || null);
        const failures: string[] = [];
        if (perfRes.status === "rejected") {
          failures.push(perfRes.reason instanceof Error ? perfRes.reason.message : "content performance");
        }
        if (vocabRes.status === "rejected") {
          failures.push(vocabRes.reason instanceof Error ? vocabRes.reason.message : "vocabulary effectiveness");
        }
        if (covRes.status === "rejected") {
          failures.push(covRes.reason instanceof Error ? covRes.reason.message : "content coverage matrix");
        }
        if (failures.length > 0) {
          setError(`Lỗi tải analytics: ${failures.join("; ")}`);
        }
      })
      .finally(() => setLoading(false));
  }, []);

  const topGaps = useMemo(
    () => (coverage ? computeTopCoverageGaps(coverage, 12) : []),
    [coverage],
  );

  if (loading) return <div className="loading">Đang tải analytics...</div>;

  const totalEnrollments = perf?.courses?.reduce((s, c) => s + c.enrollments, 0) || 0;
  const avgCompletion = perf?.courses?.length
    ? Math.round(perf.courses.reduce((s, c) => s + c.completion_rate, 0) / perf.courses.length)
    : 0;
  const totalLessonAttempts = perf?.lessons?.reduce((s, l) => s + l.attempts, 0) || 0;

  return (
    <div className="stack">
      <SectionHeader
        title="Content Analytics"
        description="Phân tích hiệu quả nội dung học & ma trận phủ sóng CEFR A1–C2"
        action={
          <Link className="btn-secondary" to="/admin/content-bank">
            Open Content Bank
          </Link>
        }
      />

      {error && <div className="form-error">{error}</div>}

      {/* Summary Cards */}
      <div className="card-grid">
        <StatCard label="Lượt đăng ký" value={String(totalEnrollments)} accent="orange" />
        <StatCard label="Tỷ lệ hoàn thành" value={`${avgCompletion}%`} accent="teal" />
        <StatCard label="Lượt làm bài" value={String(totalLessonAttempts)} accent="berry" />
        <StatCard
          label="Từ vựng"
          value={String(vocab?.total_words || 0)}
          note={`Mastery: ${Math.round(vocab?.avg_mastery_rate || 0)}%`}
          accent="ink"
        />
      </div>

      {/* Honest Content Coverage Matrix & Gap Dashboard */}
      {coverage && (
        <div className="panel">
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 12, flexWrap: "wrap" }}>
            <div>
              <h3 style={{ margin: 0 }}>Content Coverage Matrix &amp; CEFR Gap Dashboard</h3>
              <div className="table-sub">
                Strictly separates Staged/Draft candidates from QA-Verified items and Published learner-accessible DB rows.
              </div>
            </div>
            <div className="inline-actions" style={{ flexWrap: "wrap" }}>
              <StatusPill
                tone={coverage.db_content_bank_migrated ? "success" : "warning"}
                label={
                  coverage.db_content_bank_migrated
                    ? "DB Content Bank Active"
                    : "DB Pending Migration (Read-safe)"
                }
              />
              {typeof coverage.curated_starter_count === "number" && (
                <StatusPill
                  tone="info"
                  label={`Starter Fallback: ${coverage.curated_starter_count} (not counted as Published)`}
                />
              )}
            </div>
          </div>

          <div className="card-grid">
            <StatCard
              label="Staged / Draft"
              value={String(coverage.totals.staged_draft)}
              note={`Validated: ${coverage.totals.validated} · Source Confirmed: ${coverage.totals.source_confirmed}`}
              accent="orange"
            />
            <StatCard
              label="Verified (QA Passed)"
              value={String(coverage.totals.verified)}
              note={`Human Reviewed: ${coverage.totals.human_reviewed}`}
              accent="ink"
            />
            <StatCard
              label="Published (Learner)"
              value={String(coverage.totals.published_learner_accessible)}
              note="Strictly VERIFIED + PUBLISHED DB records"
              accent="teal"
            />
            <StatCard
              label="Beta Gap"
              value={String(coverage.totals.beta_gap)}
              note={`Beta Target: ${coverage.totals.beta_target} · Long-term: ${coverage.totals.long_term_target}`}
              accent="berry"
            />
          </div>

          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Content Type</th>
                  {coverage.cefr_levels.map((lvl) => (
                    <th key={lvl} style={{ textAlign: "center" }}>
                      {lvl} (Pub / Ver / Draft)
                    </th>
                  ))}
                  <th style={{ textAlign: "center" }}>Published Total</th>
                  <th style={{ textAlign: "center" }}>Beta Target / Gap</th>
                </tr>
              </thead>
              <tbody>
                {coverage.content_types.map((ctype) => {
                  const typeTotal = coverage.totals_by_content_type?.[ctype];
                  return (
                    <tr key={ctype}>
                      <td>
                        <div className="table-title">
                          {CONTENT_TYPE_LABELS[ctype as ContentBankType] || ctype}
                        </div>
                        <div className="table-sub">
                          LT Target: {typeTotal?.long_term_target ?? 0}
                        </div>
                      </td>
                      {coverage.cefr_levels.map((lvl) => {
                        const cell = coverage.matrix?.[lvl]?.[ctype];
                        const pub = cell?.published_learner_accessible ?? 0;
                        const ver = cell?.verified ?? 0;
                        const draft = cell?.staged_draft ?? 0;
                        const gap = cell?.beta_gap ?? 0;
                        const tone =
                          pub > 0 && gap === 0
                            ? "success"
                            : pub > 0 || ver > 0
                              ? "warning"
                              : "danger";
                        return (
                          <td key={`${ctype}-${lvl}`} style={{ textAlign: "center" }}>
                            <StatusPill tone={tone} label={`${pub} / ${ver} / ${draft}`} />
                            <div className="table-sub">
                              T:{cell?.beta_target ?? 0} · G:{gap}
                            </div>
                          </td>
                        );
                      })}
                      <td style={{ textAlign: "center" }}>
                        <strong>{typeTotal?.published_learner_accessible ?? 0}</strong>
                        <div className="table-sub">
                          Ver {typeTotal?.verified ?? 0} · Draft {typeTotal?.staged_draft ?? 0}
                        </div>
                      </td>
                      <td style={{ textAlign: "center" }}>
                        <StatusPill
                          tone={(typeTotal?.beta_gap ?? 0) === 0 ? "success" : "warning"}
                          label={`${typeTotal?.beta_target ?? 0} / -${typeTotal?.beta_gap ?? 0}`}
                        />
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>

          <div className="panel-inner">
            <h4 style={{ margin: 0 }}>Priority Missing CEFR × Content Gaps</h4>
            {topGaps.length === 0 ? (
              <EmptyState title="All Beta targets met" description="Every CEFR x Content cell has met its Beta published target." />
            ) : (
              <DataTable
                columns={[
                  {
                    header: "CEFR × Type",
                    render: (row) => (
                      <span className="table-title">
                        {row.cefr_level} · {CONTENT_TYPE_LABELS[row.content_type as ContentBankType] || row.content_type}
                      </span>
                    ),
                  },
                  {
                    header: "Published (Learner)",
                    render: (row) => (
                      <StatusPill
                        tone={row.published_learner_accessible > 0 ? "warning" : "danger"}
                        label={String(row.published_learner_accessible)}
                      />
                    ),
                    align: "center",
                  },
                  {
                    header: "Verified / Staged Draft",
                    render: (row) => (
                      <span className="table-meta">
                        {row.verified} verified · {row.staged_draft} staged/draft
                      </span>
                    ),
                    align: "center",
                  },
                  {
                    header: "Beta Gap",
                    render: (row) => (
                      <StatusPill tone="danger" label={`-${row.beta_gap} (Target ${row.beta_target})`} />
                    ),
                    align: "center",
                  },
                  {
                    header: "Action",
                    render: (row) => (
                      <Link
                        className="btn-secondary"
                        to={`/admin/content-bank?cefr_level=${row.cefr_level}&content_type=${row.content_type}`}
                      >
                        Review Cell
                      </Link>
                    ),
                    align: "right",
                  },
                ]}
                rows={topGaps}
              />
            )}
          </div>
        </div>
      )}

      {/* Course Performance */}
      <div className="panel">
        <h3 style={{ padding: "16px 16px 0" }}>Hiệu suất Khóa học</h3>
        {!perf?.courses?.length ? (
          <EmptyState title="Chưa có dữ liệu" description="Chưa có dữ liệu hiệu suất khóa học." />
        ) : (
          <DataTable
            columns={[
              {
                header: "Khóa học",
                render: (row) => <span className="table-title">{row.course_title}</span>,
              },
              {
                header: "Đăng ký",
                render: (row) => <span className="table-meta">{row.enrollments}</span>,
                align: "center",
              },
              {
                header: "Hoàn thành",
                render: (row) => <span className="table-meta">{row.completions}</span>,
                align: "center",
              },
              {
                header: "Tỷ lệ",
                render: (row) => (
                  <StatusPill
                    tone={row.completion_rate >= 50 ? "success" : row.completion_rate >= 20 ? "warning" : "danger"}
                    label={`${Math.round(row.completion_rate)}%`}
                  />
                ),
                align: "center",
              },
              {
                header: "Điểm TB",
                render: (row) => <span className="table-meta">{Math.round(row.avg_score)}</span>,
                align: "center",
              },
              {
                header: "Thời gian TB",
                render: (row) => <span className="table-meta">{Math.round(row.avg_time_minutes)} phút</span>,
                align: "center",
              },
            ]}
            rows={perf.courses}
          />
        )}
      </div>

      {/* Lesson Performance */}
      <div className="panel">
        <h3 style={{ padding: "16px 16px 0" }}>Hiệu suất Bài học</h3>
        {!perf?.lessons?.length ? (
          <EmptyState title="Chưa có dữ liệu" description="Chưa có dữ liệu hiệu suất bài học." />
        ) : (
          <DataTable
            columns={[
              {
                header: "Bài học",
                render: (row) => <span className="table-title">{row.lesson_title}</span>,
              },
              {
                header: "Lượt làm",
                render: (row) => <span className="table-meta">{row.attempts}</span>,
                align: "center",
              },
              {
                header: "Hoàn thành",
                render: (row) => <span className="table-meta">{row.completions}</span>,
                align: "center",
              },
              {
                header: "Điểm TB",
                render: (row) => (
                  <StatusPill
                    tone={row.avg_score >= 80 ? "success" : row.avg_score >= 50 ? "warning" : "danger"}
                    label={`${Math.round(row.avg_score)}`}
                  />
                ),
                align: "center",
              },
            ]}
            rows={perf.lessons}
          />
        )}
      </div>

      {/* Hardest Vocabulary */}
      <div className="panel">
        <h3 style={{ padding: "16px 16px 0" }}>Từ vựng khó nhất</h3>
        {!vocab?.hardest_words?.length ? (
          <EmptyState title="Chưa có dữ liệu" description="Chưa có dữ liệu từ vựng." />
        ) : (
          <DataTable
            columns={[
              {
                header: "Từ",
                render: (row) => <span className="table-title">{row.word}</span>,
              },
              {
                header: "Tỷ lệ nhớ",
                render: (row) => (
                  <StatusPill
                    tone={row.mastery_rate >= 50 ? "success" : row.mastery_rate >= 25 ? "warning" : "danger"}
                    label={`${Math.round(row.mastery_rate)}%`}
                  />
                ),
                align: "center",
              },
              {
                header: "Lượt ôn TB",
                render: (row) => <span className="table-meta">{Math.round(row.avg_reviews)}</span>,
                align: "center",
              },
            ]}
            rows={vocab.hardest_words}
          />
        )}
      </div>
    </div>
  );
};
