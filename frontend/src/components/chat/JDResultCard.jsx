import ReactMarkdown from "react-markdown";
import { FiCheck, FiTarget, FiX } from "react-icons/fi";

export default function JDResultCard({ data }) {
    const {
        match_score = 0,
        matched_skills = [],
        missing_skills = [],
        reframe_suggestions = [],
        summary = "",
    } = data ?? {};

    const clampedScore = Math.max(0, Math.min(100, Number(match_score) || 0));
    const scoreTone =
        clampedScore >= 70
            ? "text-[color:var(--app-success)]"
            : clampedScore >= 45
              ? "text-[color:var(--app-warning)]"
              : "text-[color:var(--app-danger)]";
    const barTone =
        clampedScore >= 70
            ? "bg-[color:var(--app-success)]"
            : clampedScore >= 45
              ? "bg-[color:var(--app-warning)]"
              : "bg-[color:var(--app-danger)]";

    return (
        <div className="max-w-[96%] rounded-xl border border-[color:var(--app-border)] bg-[color:var(--app-bg)]/85 p-4 sm:max-w-[88%]">
            <div className="flex items-center justify-between gap-3">
                <div className="flex items-center gap-2">
                    <FiTarget className="text-[14px] text-[color:var(--app-accent)]" />
                    <span className="font-claude-mono text-[11px] font-medium uppercase tracking-[0.16em] text-[color:var(--app-muted)]">
                        jd match analysis
                    </span>
                </div>
                <span className={`font-claude-mono text-xl font-bold tabular-nums ${scoreTone}`}>
                    {clampedScore}%
                </span>
            </div>

            {/* Score bar */}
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

            {matched_skills.length > 0 || missing_skills.length > 0 ? (
                <div className="mt-4 grid gap-3 border-t border-[color:var(--app-border)] pt-3.5 sm:grid-cols-2">
                    <div>
                        <p className="font-claude-mono mb-2 text-[10.5px] font-medium uppercase tracking-[0.14em] text-[color:var(--app-muted)]">
                            matched ({matched_skills.length})
                        </p>
                        <div className="flex flex-wrap gap-1.5">
                            {matched_skills.length > 0 ? (
                                matched_skills.map((skill) => (
                                    <span
                                        key={`m-${skill}`}
                                        className="font-claude-mono inline-flex items-center gap-1 rounded-md border border-[color:var(--app-success)]/30 bg-[color:var(--app-success-soft)] px-2 py-0.5 text-[11px] text-[color:var(--app-success)]"
                                    >
                                        <FiCheck className="text-[10.5px]" />
                                        {skill}
                                    </span>
                                ))
                            ) : (
                                <span className="font-claude-mono text-[11.5px] text-[color:var(--app-muted-2)]">
                                    none detected
                                </span>
                            )}
                        </div>
                    </div>

                    <div>
                        <p className="font-claude-mono mb-2 text-[10.5px] font-medium uppercase tracking-[0.14em] text-[color:var(--app-muted)]">
                            missing ({missing_skills.length})
                        </p>
                        <div className="flex flex-wrap gap-1.5">
                            {missing_skills.length > 0 ? (
                                missing_skills.map((skill) => (
                                    <span
                                        key={`x-${skill}`}
                                        className="font-claude-mono inline-flex items-center gap-1 rounded-md border border-[color:var(--app-danger)]/30 bg-[color:var(--app-danger-soft)] px-2 py-0.5 text-[11px] text-[color:var(--app-danger)]"
                                    >
                                        <FiX className="text-[10.5px]" />
                                        {skill}
                                    </span>
                                ))
                            ) : (
                                <span className="font-claude-mono text-[11.5px] text-[color:var(--app-success)]">
                                    all required skills covered
                                </span>
                            )}
                        </div>
                    </div>
                </div>
            ) : null}

            {reframe_suggestions.length > 0 ? (
                <div className="mt-4 space-y-2 border-t border-[color:var(--app-border)] pt-3.5">
                    <p className="font-claude-mono text-[10.5px] font-medium uppercase tracking-[0.14em] text-[color:var(--app-muted)]">
                        reframe suggestions
                    </p>
                    <div className="space-y-2">
                        {reframe_suggestions.map((suggestion, index) => (
                            <div
                                key={`${suggestion.missing_skill ?? "tip"}-${index}`}
                                className="rounded-lg border border-[color:var(--app-border)] bg-[color:var(--app-surface)] px-3 py-2.5 text-[13px] leading-relaxed"
                            >
                                <span className="font-claude-mono font-medium text-[color:var(--app-accent)]">
                                    {suggestion.missing_skill}
                                </span>
                                <span className="font-claude-mono mx-1.5 text-[color:var(--app-muted-2)]">
                                    →
                                </span>
                                <span className="font-claude-sans text-[color:var(--app-text)]">
                                    {suggestion.suggestion}
                                </span>
                            </div>
                        ))}
                    </div>
                </div>
            ) : null}
        </div>
    );
}
