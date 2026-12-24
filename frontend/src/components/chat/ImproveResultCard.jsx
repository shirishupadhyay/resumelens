import ReactMarkdown from "react-markdown";
import { FiAlertCircle, FiCheckCircle } from "react-icons/fi";

const CATEGORY_CONFIG = {
    missing: {
        label: "Missing Info",
        badgeClass:
            "border-[color:var(--app-danger)]/35 bg-[color:var(--app-danger-soft)] text-[color:var(--app-danger)]",
    },
    improve: {
        label: "Needs Improvement",
        badgeClass:
            "border-[color:var(--app-warning)]/35 bg-[color:var(--app-warning-soft)] text-[color:var(--app-warning)]",
    },
    polish: {
        label: "Optional Polish",
        badgeClass:
            "border-[color:var(--app-border-strong)] bg-[color:var(--app-surface-2)] text-[color:var(--app-muted)]",
    },
};

function resolveCategory(item) {
    const raw = String(item?.category || item?.severity || "").toLowerCase().trim();
    if (raw === "missing" || raw === "high") return CATEGORY_CONFIG.missing;
    if (raw === "improve" || raw === "medium") return CATEGORY_CONFIG.improve;
    if (raw === "polish" || raw === "low") return CATEGORY_CONFIG.polish;
    return CATEGORY_CONFIG.improve;
}

function getScoreBarTone(percent) {
    if (percent >= 75) return "bg-[color:var(--app-success)]";
    if (percent >= 50) return "bg-[color:var(--app-warning)]";
    return "bg-[color:var(--app-danger)]";
}

function getScoreTextTone(percent) {
    if (percent >= 75) return "text-[color:var(--app-success)]";
    if (percent >= 50) return "text-[color:var(--app-warning)]";
    return "text-[color:var(--app-danger)]";
}

export default function ImproveResultCard({ data }) {
    const {
        overall_score = 0,
        score_breakdown = [],
        metrics = {},
        summary = "",
        suggestions = [],
    } = data ?? {};

    const clampedScore = Math.max(0, Math.min(100, Number(overall_score) || 0));
    const scoreTone = getScoreTextTone(clampedScore);
    const barTone = getScoreBarTone(clampedScore);

    const missingItems = [];
    if (metrics?.structure?.has_email === false) {
        missingItems.push("Email address");
    }
    for (const sec of metrics?.structure?.missing_sections ?? []) {
        missingItems.push(`${sec} section`);
    }
    for (const issue of metrics?.parseability?.issues ?? []) {
        missingItems.push(issue);
    }

    return (
        <div className="max-w-[96%] rounded-xl border border-[color:var(--app-border)] bg-[color:var(--app-bg)]/85 p-4 sm:max-w-[88%]">
            <div className="flex items-center justify-between gap-3">
                <div className="flex items-center gap-2">
                    <FiCheckCircle className="text-[14px] text-[color:var(--app-accent)]" />
                    <span className="font-claude-mono text-[11px] font-medium uppercase tracking-[0.16em] text-[color:var(--app-muted)]">
                        resume review
                    </span>
                </div>
                <span className={`font-claude-mono text-xl font-bold tabular-nums ${scoreTone}`}>
                    {clampedScore}/100
                </span>
            </div>

            <div className="mt-2.5 h-1.5 w-full overflow-hidden rounded-full bg-[color:var(--app-surface-2)]">
                <div
                    className={`h-full rounded-full transition-all duration-500 ${barTone}`}
                    style={{ width: `${clampedScore}%` }}
                />
            </div>

            {Array.isArray(score_breakdown) && score_breakdown.length > 0 ? (
                <div className="mt-3.5 grid gap-2 sm:grid-cols-2">
                    {score_breakdown.map((item) => {
                        const max = Math.max(1, Number(item.max) || 25);
                        const val = Math.max(0, Math.min(max, Number(item.score) || 0));
                        const pct = Math.round((val / max) * 100);
                        return (
                            <div
                                key={item.key || item.label}
                                className="rounded-lg border border-[color:var(--app-border)] bg-[color:var(--app-surface)] px-3 py-2.5"
                            >
                                <div className="flex items-center justify-between gap-2">
                                    <span className="font-claude-mono text-[11px] font-medium text-[color:var(--app-text)]">
                                        {item.label}
                                    </span>
                                    <span
                                        className={`font-claude-mono text-[11.5px] font-semibold tabular-nums ${getScoreTextTone(pct)}`}
                                    >
                                        {val}/{max}
                                    </span>
                                </div>
                                <div className="mt-1.5 h-1 w-full overflow-hidden rounded-full bg-[color:var(--app-surface-2)]">
                                    <div
                                        className={`h-full rounded-full ${getScoreBarTone(pct)}`}
                                        style={{ width: `${pct}%` }}
                                    />
                                </div>
                                {item.note ? (
                                    <p className="font-claude-sans mt-1.5 text-[11.5px] leading-snug text-[color:var(--app-muted)]">
                                        {item.note}
                                    </p>
                                ) : null}
                            </div>
                        );
                    })}
                </div>
            ) : null}

            {missingItems.length > 0 ? (
                <div className="mt-3.5 rounded-lg border border-[color:var(--app-danger)]/30 bg-[color:var(--app-danger-soft)] px-3 py-2.5">
                    <div className="flex items-center gap-1.5">
                        <FiAlertCircle className="shrink-0 text-[13px] text-[color:var(--app-danger)]" />
                        <span className="font-claude-mono text-[10.5px] font-semibold uppercase tracking-[0.14em] text-[color:var(--app-danger)]">
                            missing / detected blockers
                        </span>
                    </div>
                    <div className="mt-2 flex flex-wrap gap-1.5">
                        {missingItems.map((label) => (
                            <span
                                key={label}
                                className="font-claude-mono rounded-md border border-[color:var(--app-danger)]/30 bg-[color:var(--app-surface)] px-2 py-0.5 text-[11px] text-[color:var(--app-danger)]"
                            >
                                {label}
                            </span>
                        ))}
                    </div>
                </div>
            ) : null}

            {summary ? (
                <div className="rl-prose mt-3.5 text-[14px]">
                    <ReactMarkdown>{summary}</ReactMarkdown>
                </div>
            ) : null}

            {suggestions.length > 0 ? (
                <div className="mt-4 space-y-2.5 border-t border-[color:var(--app-border)] pt-3.5">
                    <p className="font-claude-mono text-[10.5px] font-medium uppercase tracking-[0.14em] text-[color:var(--app-muted)]">
                        action items ({suggestions.length})
                    </p>
                    {suggestions.map((item, index) => {
                        const badge = resolveCategory(item);
                        return (
                            <div
                                key={`${item.section ?? "sec"}-${index}`}
                                className="rounded-lg border border-[color:var(--app-border)] bg-[color:var(--app-surface)] p-3 text-[13px]"
                            >
                                <div className="mb-1.5 flex items-center justify-between gap-2">
                                    <span className="font-claude-mono text-[11.5px] font-medium text-[color:var(--app-text)]">
                                        {item.section || "General"}
                                    </span>
                                    <span
                                        className={`font-claude-mono rounded-md border px-2 py-0.5 text-[10.5px] font-medium ${badge.badgeClass}`}
                                    >
                                        {badge.label}
                                    </span>
                                </div>
                                {item.issue ? (
                                    <p className="font-claude-sans text-[12.5px] text-[color:var(--app-muted)]">
                                        <span className="font-claude-mono mr-1.5 text-[11px] font-medium text-[color:var(--app-text)]">
                                            Finding:
                                        </span>
                                        {item.issue}
                                    </p>
                                ) : null}
                                {item.suggestion ? (
                                    <p className="font-claude-sans mt-1.5 text-[13px] leading-relaxed text-[color:var(--app-text)]">
                                        <span className="font-claude-mono mr-1.5 text-[11px] font-medium text-[color:var(--app-accent)]">
                                            Fix:
                                        </span>
                                        {item.suggestion}
                                    </p>
                                ) : null}
                            </div>
                        );
                    })}
                </div>
            ) : null}
        </div>
    );
}
