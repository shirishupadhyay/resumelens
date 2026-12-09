import { useMemo, useState } from "react";
import ReactMarkdown from "react-markdown";
import { FiCheck, FiCopy, FiFileText } from "react-icons/fi";
import ImproveResultCard from "./ImproveResultCard";
import JDResultCard from "./JDResultCard";

export default function Message({ message }) {
    const [copied, setCopied] = useState(false);

    const groupedSources = useMemo(() => {
        if (!Array.isArray(message.sources) || message.sources.length === 0) return [];
        const counts = new Map();
        for (const src of message.sources) {
            counts.set(src, (counts.get(src) ?? 0) + 1);
        }
        return Array.from(counts.entries());
    }, [message.sources]);

    if (message.type === "jd-result") {
        return <JDResultCard data={message.data} />;
    }

    if (message.type === "improve-result") {
        return <ImproveResultCard data={message.data} />;
    }

    const isUser = message.role === "user";

    const handleCopy = async () => {
        try {
            await navigator.clipboard.writeText(message.content ?? "");
            setCopied(true);
            setTimeout(() => setCopied(false), 1500);
        } catch {
            // Clipboard permission unavailable
        }
    };

    if (isUser) {
        return (
            <div className="ml-auto max-w-[88%] sm:max-w-[76%]">
                <div className="rounded-xl border border-[color:var(--app-user-border)] bg-[color:var(--app-user-bg)] px-4 py-3 text-[14.5px] leading-relaxed text-[color:var(--app-text)]">
                    <div className="flex items-start gap-2.5">
                        <span className="font-claude-mono mt-0.5 select-none text-[12px] font-semibold text-[color:var(--app-accent)]">
                            &gt;
                        </span>
                        <span className="font-claude-sans whitespace-pre-wrap break-words">
                            {message.content}
                        </span>
                    </div>
                </div>
            </div>
        );
    }

    return (
        <div className="group max-w-[94%] sm:max-w-[84%]">
            {groupedSources.length > 0 || typeof message.latencyMs === "number" ? (
                <div className="font-claude-mono mb-1.5 flex items-center gap-2 text-[11px] text-[color:var(--app-muted)]">
                    <span className="text-[color:var(--app-accent)]">✻</span>
                    <span>
                        {groupedSources.length > 0
                            ? `retrieved ${message.sources.length} chunk${message.sources.length === 1 ? "" : "s"}`
                            : "response ready"}
                        {typeof message.latencyMs === "number" ? ` · ${message.latencyMs}ms` : ""}
                    </span>
                </div>
            ) : null}

            <div
                className={`relative rounded-xl border px-4 py-3.5 ${
                    message.isError
                        ? "border-[color:var(--app-danger)]/35 bg-[color:var(--app-danger-soft)] text-[color:var(--app-danger)]"
                        : "border-[color:var(--app-border)] bg-[color:var(--app-bg)]/85 text-[color:var(--app-text)]"
                }`}
            >
                <div className="mb-1.5 flex items-center justify-between gap-2">
                    <span className="font-claude-mono select-none text-[11px] font-medium text-[color:var(--app-muted)]">
                        <span className="text-[color:var(--app-accent)]">●</span> resume-lens
                    </span>

                    {!message.isError && message.content ? (
                        <button
                            type="button"
                            onClick={handleCopy}
                            className="font-claude-mono inline-flex items-center gap-1 rounded-md border border-transparent px-1.5 py-0.5 text-[10.5px] text-[color:var(--app-muted)] opacity-0 transition hover:border-[color:var(--app-border)] hover:bg-[color:var(--app-surface-2)] hover:text-[color:var(--app-text)] group-hover:opacity-100 focus:opacity-100"
                            title="Copy response"
                        >
                            {copied ? (
                                <>
                                    <FiCheck className="text-[11px] text-[color:var(--app-success)]" />
                                    <span className="text-[color:var(--app-success)]">copied</span>
                                </>
                            ) : (
                                <>
                                    <FiCopy className="text-[11px]" />
                                    <span>copy</span>
                                </>
                            )}
                        </button>
                    ) : null}
                </div>

                {message.isError ? (
                    <p className="font-claude-mono text-[13px] leading-relaxed">{message.content}</p>
                ) : (
                    <div className="rl-prose">
                        <ReactMarkdown>{message.content}</ReactMarkdown>
                    </div>
                )}
            </div>

            {groupedSources.length > 0 ? (
                <div className="mt-2 flex flex-wrap gap-1.5">
                    {groupedSources.map(([source, count]) => (
                        <span
                            key={source}
                            className="font-claude-mono inline-flex items-center gap-1.5 rounded-md border border-[color:var(--app-border)] bg-[color:var(--app-surface-2)]/70 px-2 py-0.5 text-[11px] text-[color:var(--app-muted)]"
                        >
                            <FiFileText className="text-[10.5px] text-[color:var(--app-accent)]" />
                            <span>{source}</span>
                            {count > 1 ? (
                                <span className="text-[color:var(--app-muted-2)]">×{count}</span>
                            ) : null}
                        </span>
                    ))}
                </div>
            ) : null}
        </div>
    );
}
