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
            <div className="ml-auto max-w-[85%] sm:max-w-[74%]">
                <div className="rounded-2xl rounded-br-sm border border-[color:var(--app-user-border)] bg-[color:var(--app-user-bg)] px-4 py-2.5 text-[14.5px] leading-relaxed text-[color:var(--app-text)]">
                    <span className="whitespace-pre-wrap break-words">
                        {message.content}
                    </span>
                </div>
            </div>
        );
    }

    return (
        <div className="group max-w-[94%] sm:max-w-[84%]">
            <div
                className={`relative rounded-2xl rounded-bl-sm border px-4 py-3.5 ${
                    message.isError
                        ? "border-[color:var(--app-danger)]/35 bg-[color:var(--app-danger-soft)] text-[color:var(--app-danger)]"
                        : "border-[color:var(--app-border)] bg-[color:var(--app-bg)]/60 text-[color:var(--app-text)]"
                }`}
            >
                {!message.isError && message.content ? (
                    <button
                        type="button"
                        onClick={handleCopy}
                        className="absolute right-2.5 top-2.5 inline-flex items-center gap-1 rounded-md border border-[color:var(--app-border)] bg-[color:var(--app-surface)] px-2 py-1 text-[11px] font-medium text-[color:var(--app-muted)] opacity-0 transition hover:text-[color:var(--app-text)] group-hover:opacity-100 focus:opacity-100"
                        title="Copy response"
                    >
                        {copied ? (
                            <>
                                <FiCheck className="text-[11px] text-[color:var(--app-success)]" />
                                <span className="text-[color:var(--app-success)]">Copied</span>
                            </>
                        ) : (
                            <>
                                <FiCopy className="text-[11px]" />
                                <span>Copy</span>
                            </>
                        )}
                    </button>
                ) : null}

                {message.isError ? (
                    <p className="text-[13.5px] leading-relaxed">{message.content}</p>
                ) : (
                    <div className="rl-prose pr-12">
                        <ReactMarkdown>{message.content}</ReactMarkdown>
                    </div>
                )}
            </div>

            {groupedSources.length > 0 ? (
                <div className="mt-1.5 flex flex-wrap items-center gap-1.5 px-1">
                    {groupedSources.map(([source, count]) => (
                        <span
                            key={source}
                            className="inline-flex items-center gap-1 rounded-full border border-[color:var(--app-border)] bg-[color:var(--app-surface-2)] px-2.5 py-0.5 text-[11px] text-[color:var(--app-muted)]"
                        >
                            <FiFileText className="text-[10.5px] text-[color:var(--app-muted-2)]" />
                            <span>
                                {source}
                                {count > 1 ? ` (${count} matches)` : ""}
                            </span>
                        </span>
                    ))}
                </div>
            ) : null}
        </div>
    );
}
