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
        <div className="max-w-[96%] rounded-2xl border border-[color:var(--app-border)] bg-[color:var(--app-surface)] p-4 shadow-2xs sm:max-w-[88%]">
            <div className="flex items-center justify-between gap-3">
                <div className="flex items-center gap-2">
                    <FiTarget className="text-[15px] text-[color:var(--app-accent)]" />
                    <span className="text-[13px] font-semibold text-[color:var(--app-text)]">
                        Job Description Match
                    </span>
                </div>
                <span className={`font-num text-xl font-bold ${scoreTone}`}>
                    {clampedScore}%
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

            {matched_skills.length > 0 || missing_skills.length > 0 ? (
                <div className="mt-4 grid gap-3 border-t border-[color:var(--app-border)] pt-3.5 sm:grid-cols-2">
                    <div>
                        <p className="mb-2 text-xs font-semibold text-[color:var(--app-muted)]">
                            Matched Skills ({matched_skills.length})
                        </p>
                        <div className="flex flex-wrap gap-1.5">
                            {matched_skills.length > 0 ? (
                                matched_skills.map((skill) => (
                                    <span
                                        key={`m-${skill}`}
                                        className="inline-flex items-center gap-1 rounded-full border border-[color:var(--app-success)]/30 bg-[color:var(--app-success-soft)] px-2.5 py-0.5 text-xs font-medium text-[color:var(--app-success)]"
                                    >
                                        <FiCheck className="text-[11px]" />
                                        {skill}
                                    </span>
                                ))
                            ) : (
                                <span className="text-xs text-[color:var(--app-muted-2)]">
                                    None detected
                                </span>
                            )}
                        </div>
                    </div>

                    <div>
                        <p className="mb-2 text-xs font-semibold text-[color:var(--app-muted)]">
                            Missing Skills ({missing_skills.length})
                        </p>
                        <div className="flex flex-wrap gap-1.5">
                            {missing_skills.length > 0 ? (
                                missing_skills.map((skill) => (
                                    <span
                                        key={`x-${skill}`}
                                        className="inline-flex items-center gap-1 rounded-full border border-[color:var(--app-danger)]/30 bg-[color:var(--app-danger-soft)] px-2.5 py-0.5 text-xs font-medium text-[color:var(--app-danger)]"
                                    >
                                        <FiX className="text-[11px]" />
                                        {skill}
                                    </span>
                                ))
                            ) : (
                                <span className="text-xs font-medium text-[color:var(--app-success)]">
                                    All required skills covered
                                </span>
                            )}
                        </div>
                    </div>
                </div>
            ) : null}

            {reframe_suggestions.length > 0 ? (
                <div className="mt-4 space-y-2 border-t border-[color:var(--app-border)] pt-3.5">
                    <p className="text-xs font-semibold text-[color:var(--app-muted)]">
                        How to Reframe Experience
                    </p>
                    <div className="space-y-2">
                        {reframe_suggestions.map((suggestion, index) => (
                            <div
                                key={`${suggestion.missing_skill ?? "tip"}-${index}`}
                                className="rounded-xl border border-[color:var(--app-border)] bg-[color:var(--app-bg)]/50 px-3.5 py-2.5 text-[13px] leading-relaxed"
                            >
                                <span className="font-semibold text-[color:var(--app-accent)]">
                                    {suggestion.missing_skill}:
                                </span>{" "}
                                <span className="text-[color:var(--app-text)]">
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
