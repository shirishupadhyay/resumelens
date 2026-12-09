import ReactMarkdown from "react-markdown";
import { FiCheckCircle } from "react-icons/fi";

const SEVERITY_STYLES = {
    high: "border-[color:var(--app-danger)]/35 bg-[color:var(--app-danger-soft)] text-[color:var(--app-danger)]",
    medium: "border-[color:var(--app-warning)]/35 bg-[color:var(--app-warning-soft)] text-[color:var(--app-warning)]",
    low: "border-[color:var(--app-success)]/35 bg-[color:var(--app-success-soft)] text-[color:var(--app-success)]",
};

export default function ImproveResultCard({ data }) {
    const { overall_score = 0, summary = "", suggestions = [] } = data ?? {};

    const clampedScore = Math.max(0, Math.min(100, Number(overall_score) || 0));
    const scoreTone =
        clampedScore >= 75
            ? "text-[color:var(--app-success)]"
            : clampedScore >= 50
              ? "text-[color:var(--app-warning)]"
              : "text-[color:var(--app-danger)]";
    const barTone =
        clampedScore >= 75
            ? "bg-[color:var(--app-success)]"
            : clampedScore >= 50
              ? "bg-[color:var(--app-warning)]"
              : "bg-[color:var(--app-danger)]";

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

            {summary ? (
                <div className="rl-prose mt-3.5 text-[14px]">
                    <ReactMarkdown>{summary}</ReactMarkdown>
                </div>
            ) : null}

            {suggestions.length > 0 ? (
                <div className="mt-4 space-y-2.5 border-t border-[color:var(--app-border)] pt-3.5">
                    <p className="font-claude-mono text-[10.5px] font-medium uppercase tracking-[0.14em] text-[color:var(--app-muted)]">
                        suggestions ({suggestions.length})
                    </p>
                    {suggestions.map((item, index) => {
                        const sev = String(item.severity || "medium").toLowerCase();
                        const sevClass = SEVERITY_STYLES[sev] || SEVERITY_STYLES.medium;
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
                                        className={`font-claude-mono rounded-md border px-1.5 py-0.5 text-[10px] uppercase tracking-wider ${sevClass}`}
                                    >
                                        {sev}
                                    </span>
                                </div>
                                {item.issue ? (
                                    <p className="font-claude-sans text-[12.5px] text-[color:var(--app-muted)]">
                                        {item.issue}
                                    </p>
                                ) : null}
                                {item.suggestion ? (
                                    <p className="font-claude-sans mt-1.5 text-[13px] leading-relaxed text-[color:var(--app-text)]">
                                        <span className="font-claude-mono mr-1.5 text-[color:var(--app-accent)]">
                                            →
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
