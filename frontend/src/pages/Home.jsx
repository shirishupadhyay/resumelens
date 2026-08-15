import { useEffect, useMemo, useRef, useState } from "react";
import {
    FiArrowRight,
    FiCheckCircle,
    FiCpu,
    FiFileText,
    FiTarget,
    FiTerminal,
    FiUploadCloud,
    FiWifi,
} from "react-icons/fi";

import Navbar from "../components/layout/Navbar";
import { analyzeJD, sendCareerQuestion, uploadResume } from "../services/api";

const TRACE_STEPS = [
    "embedding query…",
    "searching resume index…",
    "ranking chunks…",
    "composing response…",
];

const initialMessages = [
    {
        id: "welcome",
        role: "assistant",
        content:
            "Upload a resume, then ask a direct question. Every answer is grounded in the chunks retrieved from your document — you'll see the trace above each reply.",
    },
];

export default function Home() {
    const [draftMessage, setDraftMessage] = useState("");
    const [messages, setMessages] = useState(initialMessages);
    const [resumeFile, setResumeFile] = useState(null);
    const [indexedFilename, setIndexedFilename] = useState(null);
    const [uploadStatus, setUploadStatus] = useState("no file indexed");
    const [chunkCount, setChunkCount] = useState(0);
    const [isUploading, setIsUploading] = useState(false);
    const [isThinking, setIsThinking] = useState(false);
    const [traceIndex, setTraceIndex] = useState(0);
    const [lastLatencyMs, setLastLatencyMs] = useState(null);
    const [errorMessage, setErrorMessage] = useState("");
    const [isThemeFlipped, setIsThemeFlipped] = useState(
        () => localStorage.getItem("careergpt-theme") === "light",
    );

    const [jdText, setJdText] = useState("");
    const [isAnalyzingJD, setIsAnalyzingJD] = useState(false);

    const fileInputRef = useRef(null);
    const scrollRef = useRef(null);

    const isIndexed = Boolean(resumeFile);

    useEffect(() => {
        const theme = isThemeFlipped ? "light" : "dark";
        document.documentElement.dataset.theme = theme;
        localStorage.setItem("careergpt-theme", theme);
    }, [isThemeFlipped]);

    useEffect(() => {
        if (!isThinking) {
            setTraceIndex(0);
            return undefined;
        }
        const interval = setInterval(() => {
            setTraceIndex((current) => (current + 1) % TRACE_STEPS.length);
        }, 650);
        return () => clearInterval(interval);
    }, [isThinking]);

    useEffect(() => {
        scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
    }, [messages, isThinking]);

    const handleUploadClick = () => {
        fileInputRef.current?.click();
    };

    const handleUploadChange = async (event) => {
        const selectedFile = event.target.files?.[0];
        event.target.value = "";

        if (!selectedFile) return;

        if (!selectedFile.name.toLowerCase().endsWith(".pdf")) {
            setErrorMessage("Only PDF files are indexable right now.");
            return;
        }

        setErrorMessage("");
        setIsUploading(true);

        try {
            const response = await uploadResume(selectedFile);
            setResumeFile(selectedFile);
            setIndexedFilename(response.filename);
            setChunkCount(response.chunks ?? 0);
            setUploadStatus(`${response.filename} · ${response.chunks} chunks indexed`);
            setMessages((current) => [
                ...current,
                {
                    id: `upload-${Date.now()}`,
                    role: "assistant",
                    content: `${response.filename} is indexed. Ask about role fit, gaps, or how to frame a project — I'll pull straight from the document. You can also paste a job description in the sidebar to check your match.`,
                },
            ]);
        } catch (uploadError) {
            setErrorMessage(uploadError?.response?.data?.detail || "Upload failed. Check the backend and try again.");
            setUploadStatus("upload failed");
        } finally {
            setIsUploading(false);
        }
    };

    const handleSendMessage = async () => {
        const trimmedQuestion = draftMessage.trim();
        if (!trimmedQuestion || isThinking) return;

        setErrorMessage("");
        setDraftMessage("");
        setMessages((current) => [
            ...current,
            { id: `user-${Date.now()}`, role: "user", content: trimmedQuestion },
        ]);
        setIsThinking(true);
        const startedAt = performance.now();

        try {
            const response = await sendCareerQuestion(trimmedQuestion);
            const elapsed = Math.round(performance.now() - startedAt);
            setLastLatencyMs(elapsed);

            setMessages((current) => [
                ...current,
                {
                    id: `assistant-${Date.now()}`,
                    role: "assistant",
                    content: response.answer,
                    sources: response.sources ?? [],
                    latencyMs: elapsed,
                },
            ]);
        } catch (chatError) {
            setMessages((current) => [
                ...current,
                {
                    id: `assistant-error-${Date.now()}`,
                    role: "assistant",
                    content: chatError?.response?.data?.detail || "Couldn't reach the agent. Try again in a moment.",
                    isError: true,
                },
            ]);
        } finally {
            setIsThinking(false);
        }
    };

    const handleAnalyzeJD = async () => {
        const trimmedJD = jdText.trim();
        if (!trimmedJD || isAnalyzingJD) return;

        if (!indexedFilename) {
            setErrorMessage("Upload a resume before analyzing against a job description.");
            return;
        }

        setErrorMessage("");
        setIsAnalyzingJD(true);
        setMessages((current) => [
            ...current,
            {
                id: `user-jd-${Date.now()}`,
                role: "user",
                content: "Analyze my resume against this job description.",
            },
        ]);

        try {
            const result = await analyzeJD(indexedFilename, trimmedJD);
            setMessages((current) => [
                ...current,
                {
                    id: `assistant-jd-${Date.now()}`,
                    role: "assistant",
                    type: "jd-result",
                    data: result,
                },
            ]);
            setJdText("");
        } catch (jdError) {
            setMessages((current) => [
                ...current,
                {
                    id: `assistant-jd-error-${Date.now()}`,
                    role: "assistant",
                    content: jdError?.response?.data?.detail || "JD analysis failed. Try again.",
                    isError: true,
                },
            ]);
        } finally {
            setIsAnalyzingJD(false);
        }
    };

    const latestAssistantMessage = useMemo(
        () => [...messages].reverse().find((message) => message.role === "assistant") ?? initialMessages[0],
        [messages],
    );

    return (
        <div className="relative flex min-h-screen flex-col overflow-hidden bg-[color:var(--app-bg)] text-[color:var(--app-text)] transition-colors duration-300">
            <style>{`
                @import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:wght@400;500;600&display=swap');

                :root[data-theme='dark'] {
                    --app-bg: #0a0e14;
                    --app-surface: #10161f;
                    --app-border: #212d3d;
                    --app-text: #e8eef5;
                    --app-muted: #93a3b8;
                    --app-accent: #5eead4;
                    --app-accent-soft: rgba(94, 234, 212, 0.1);
                    --app-user: #7dd3fc;
                    --app-user-soft: rgba(125, 211, 252, 0.12);
                    --app-accent-2: #fbbf24;
                    --app-danger: #fb7185;
                    --app-success: #4ade80;
                    --app-success-soft: rgba(74, 222, 128, 0.1);
                }
                :root[data-theme='light'] {
                    --app-bg: #eef1f5;
                    --app-surface: #ffffff;
                    --app-border: #d7dee6;
                    --app-text: #10161f;
                    --app-muted: #4b5b6d;
                    --app-accent: #0f8a7c;
                    --app-accent-soft: rgba(15, 138, 124, 0.09);
                    --app-user: #0369a1;
                    --app-user-soft: rgba(3, 105, 161, 0.08);
                    --app-accent-2: #b6740e;
                    --app-danger: #c23b3e;
                    --app-success: #15803d;
                    --app-success-soft: rgba(21, 128, 61, 0.08);
                }
                .cg-display { font-family: 'Space Mono', 'IBM Plex Mono', monospace; }
                .cg-mono { font-family: 'IBM Plex Mono', monospace; }
                .cg-body { font-family: 'IBM Plex Sans', sans-serif; }

                @keyframes cg-blink { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } }
                .cg-cursor::after {
                    content: '';
                    display: inline-block;
                    width: 7px;
                    height: 15px;
                    margin-left: 2px;
                    background: var(--app-accent);
                    animation: cg-blink 1s step-end infinite;
                    vertical-align: -2px;
                }
                @keyframes cg-pulse { 0%, 100% { opacity: 0.4; } 50% { opacity: 1; } }
                .cg-led { animation: cg-pulse 1.8s ease-in-out infinite; }

                .cg-scroll::-webkit-scrollbar { width: 8px; }
                .cg-scroll::-webkit-scrollbar-track { background: transparent; }
                .cg-scroll::-webkit-scrollbar-thumb { background: var(--app-border); border-radius: 8px; }
            `}</style>

            <div className="pointer-events-none absolute inset-0 bg-[linear-gradient(rgba(127,150,175,0.06)_1px,transparent_1px),linear-gradient(90deg,rgba(127,150,175,0.06)_1px,transparent_1px)] bg-[size:44px_44px] [mask-image:radial-gradient(circle_at_top,black,transparent_75%)]" />

            <div className="relative flex flex-1 flex-col">
                <Navbar
                    isThemeFlipped={isThemeFlipped}
                    onThemeToggle={() => setIsThemeFlipped((current) => !current)}
                    onUploadClick={handleUploadClick}
                />

                <main className="mx-auto grid w-full max-w-6xl flex-1 gap-4 px-4 py-5 sm:px-6 lg:grid-cols-[320px_minmax(0,1fr)] lg:px-8 lg:py-6">
                    {/* EXPLORER PANEL */}
                    <section className="flex flex-col gap-4 rounded-xl border border-[color:var(--app-border)] bg-[color:var(--app-surface)] p-4">
                        <div>
                            <p className="cg-mono text-[11px] font-medium uppercase tracking-[0.2em] text-[color:var(--app-muted)]">
                                careergpt / explorer
                            </p>
                            <h1 className="cg-display mt-2 text-2xl font-bold leading-tight tracking-tight sm:text-[27px]">
                                Ask your resume
                                <span className="text-[color:var(--app-accent)]">_</span>
                            </h1>
                            <p className="cg-body mt-3 text-[14px] leading-6 text-[color:var(--app-muted)]">
                                A retrieval-backed agent. Index a PDF, then query it directly —
                                gaps, role fit, project framing, interview prep.
                            </p>
                        </div>

                        <button
                            type="button"
                            onClick={handleUploadClick}
                            disabled={isUploading}
                            className="group flex items-center gap-3 rounded-lg border border-dashed border-[color:var(--app-border)] bg-[color:var(--app-accent-soft)] px-3 py-3 text-left transition hover:border-[color:var(--app-accent)] disabled:opacity-60"
                        >
                            <div className="grid h-9 w-9 shrink-0 place-items-center rounded-md bg-[color:var(--app-text)] text-[color:var(--app-bg)]">
                                <FiUploadCloud className="text-base" />
                            </div>
                            <div className="min-w-0 flex-1">
                                <p className="cg-mono text-[13px] font-medium text-[color:var(--app-text)]">
                                    {isUploading ? "indexing…" : "+ add resume.pdf"}
                                </p>
                                <p className="cg-body mt-0.5 truncate text-[13px] text-[color:var(--app-muted)]">
                                    drop a PDF to index it
                                </p>
                            </div>
                            <FiArrowRight className="shrink-0 text-sm text-[color:var(--app-muted)] transition group-hover:translate-x-0.5" />
                        </button>

                        <div className="rounded-lg border border-[color:var(--app-border)] p-3">
                            <p className="cg-mono text-[11px] uppercase tracking-[0.2em] text-[color:var(--app-muted)]">
                                workspace
                            </p>
                            <div className="mt-2 flex items-center gap-2.5 rounded-md bg-[color:var(--app-accent-soft)] px-2.5 py-2">
                                <span
                                    className={`h-1.5 w-1.5 shrink-0 rounded-full ${isIndexed ? "cg-led bg-[color:var(--app-accent)]" : "bg-[color:var(--app-muted)]"}`}
                                />
                                <FiFileText className="shrink-0 text-[14px] text-[color:var(--app-muted)]" />
                                <span className="cg-mono truncate text-[13px] text-[color:var(--app-text)]">
                                    {resumeFile?.name ?? "resume.pdf"}
                                </span>
                            </div>
                            <p className="cg-mono mt-2 text-[12px] text-[color:var(--app-muted)]">{uploadStatus}</p>
                        </div>

                        {/* JD MATCH PANEL */}
                        <div className="rounded-lg border border-[color:var(--app-border)] p-3">
                            <p className="cg-mono text-[11px] uppercase tracking-[0.2em] text-[color:var(--app-muted)]">
                                jd match
                            </p>
                            <textarea
                                value={jdText}
                                onChange={(event) => setJdText(event.target.value)}
                                placeholder="paste a job description…"
                                rows={5}
                                disabled={isAnalyzingJD}
                                className="cg-body mt-2 w-full resize-none rounded-md border border-[color:var(--app-border)] bg-[color:var(--app-bg)] px-2.5 py-2 text-[13px] leading-5 text-[color:var(--app-text)] outline-none placeholder:text-[color:var(--app-muted)] disabled:opacity-60"
                            />
                            <button
                                type="button"
                                onClick={handleAnalyzeJD}
                                disabled={isAnalyzingJD || !jdText.trim() || !isIndexed}
                                className="cg-mono mt-2 flex w-full items-center justify-center gap-2 rounded-md bg-[color:var(--app-accent)] px-3 py-2.5 text-[13px] font-medium text-[#04120f] transition hover:-translate-y-0.5 disabled:opacity-40 disabled:hover:translate-y-0"
                            >
                                <FiTarget className="text-sm" />
                                {isAnalyzingJD ? "analyzing…" : "analyze fit"}
                            </button>
                            {!isIndexed ? (
                                <p className="cg-mono mt-1.5 text-[11px] text-[color:var(--app-muted)]">
                                    upload a resume first
                                </p>
                            ) : null}
                        </div>

                        <div className="mt-auto space-y-2 rounded-lg border border-[color:var(--app-border)] p-3">
                            <p className="cg-mono text-[11px] uppercase tracking-[0.2em] text-[color:var(--app-muted)]">
                                system
                            </p>
                            <div className="flex items-center gap-2 text-[13px] text-[color:var(--app-muted)]">
                                <FiCpu className="text-[14px] text-[color:var(--app-accent)]" />
                                <span className="cg-mono">retrieval-augmented, top-k reranked</span>
                            </div>
                            <div className="flex items-center gap-2 text-[13px] text-[color:var(--app-muted)]">
                                <FiCheckCircle className="text-[14px] text-[color:var(--app-accent)]" />
                                <span className="cg-mono">answers cite retrieved chunks</span>
                            </div>
                        </div>

                        {errorMessage ? (
                            <div className="cg-mono rounded-lg border border-[color:var(--app-danger)]/30 bg-[color:var(--app-danger)]/10 px-3 py-2.5 text-[13px] text-[color:var(--app-danger)]">
                                error: {errorMessage}
                            </div>
                        ) : null}
                    </section>

                    {/* CONSOLE / CHAT PANEL */}
                    <section className="flex min-h-[600px] flex-col rounded-xl border border-[color:var(--app-border)] bg-[color:var(--app-surface)]">
                        <div className="flex items-center justify-between gap-3 border-b border-[color:var(--app-border)] px-4 py-3 sm:px-5">
                            <div className="flex items-center gap-2">
                                <FiTerminal className="text-[14px] text-[color:var(--app-accent)]" />
                                <span className="cg-mono text-[13px] text-[color:var(--app-muted)]">
                                    ~/career-agent/chat.log
                                </span>
                            </div>
                            <div className="cg-mono hidden rounded-full border border-[color:var(--app-border)] px-2.5 py-1 text-[11px] uppercase tracking-[0.18em] text-[color:var(--app-muted)] sm:block">
                                {latestAssistantMessage.role === "assistant" ? "ready" : "waiting"}
                            </div>
                        </div>

                        <div ref={scrollRef} className="cg-scroll flex-1 space-y-4 overflow-y-auto px-4 py-4 sm:px-5">
                            {messages.map((message) => {
                                const isUser = message.role === "user";

                                if (message.type === "jd-result") {
                                    const { match_score, matched_skills, missing_skills, reframe_suggestions, summary } =
                                        message.data ?? {};
                                    return (
                                        <div
                                            key={message.id}
                                            className="max-w-[90%] rounded-lg border border-[color:var(--app-border)] bg-[color:var(--app-bg)] p-4 sm:max-w-[85%]"
                                        >
                                            <div className="flex items-center justify-between">
                                                <span className="cg-mono text-[12px] uppercase tracking-[0.2em] text-[color:var(--app-muted)]">
                                                    jd match
                                                </span>
                                                <span className="cg-display text-xl font-bold text-[color:var(--app-accent)]">
                                                    {match_score ?? 0}%
                                                </span>
                                            </div>

                                            {summary ? (
                                                <p className="cg-body mt-2 text-[14.5px] leading-7 text-[color:var(--app-text)]">
                                                    {summary}
                                                </p>
                                            ) : null}

                                            <div className="mt-3 flex flex-wrap gap-1.5">
                                                {(matched_skills ?? []).map((skill) => (
                                                    <span
                                                        key={`m-${skill}`}
                                                        className="cg-mono rounded-full border border-[color:var(--app-success)]/40 bg-[color:var(--app-success-soft)] px-2.5 py-1 text-[11px] text-[color:var(--app-success)]"
                                                    >
                                                        ✓ {skill}
                                                    </span>
                                                ))}
                                                {(missing_skills ?? []).map((skill) => (
                                                    <span
                                                        key={`x-${skill}`}
                                                        className="cg-mono rounded-full border border-[color:var(--app-danger)]/30 bg-[color:var(--app-danger)]/10 px-2.5 py-1 text-[11px] text-[color:var(--app-danger)]"
                                                    >
                                                        ✗ {skill}
                                                    </span>
                                                ))}
                                            </div>

                                            {reframe_suggestions?.length > 0 ? (
                                                <div className="mt-3 space-y-2.5 border-t border-[color:var(--app-border)] pt-3">
                                                    {reframe_suggestions.map((suggestion, index) => (
                                                        <div key={index} className="text-[13.5px] leading-6">
                                                            <span className="cg-mono text-[color:var(--app-accent-2)]">
                                                                {suggestion.missing_skill}:{" "}
                                                            </span>
                                                            <span className="cg-body text-[color:var(--app-muted)]">
                                                                {suggestion.suggestion}
                                                            </span>
                                                        </div>
                                                    ))}
                                                </div>
                                            ) : null}
                                        </div>
                                    );
                                }

                                return (
                                    <div key={message.id} className={`max-w-[90%] sm:max-w-[75%] ${isUser ? "ml-auto" : ""}`}>
                                        {!isUser && Array.isArray(message.sources) && message.sources.length > 0 ? (
                                            <p className="cg-mono mb-1.5 text-[12px] text-[color:var(--app-muted)]">
                                                retrieved {message.sources.length} chunk{message.sources.length === 1 ? "" : "s"}
                                                {typeof message.latencyMs === "number" ? ` · ${message.latencyMs}ms` : ""}
                                            </p>
                                        ) : null}

                                        <div
                                            className={`rounded-lg border px-4 py-3.5 text-[15px] leading-7 ${
                                                isUser
                                                    ? "border-[color:var(--app-user)] bg-[color:var(--app-user)] text-[#03202e]"
                                                    : message.isError
                                                      ? "border-[color:var(--app-danger)]/30 bg-[color:var(--app-danger)]/10 text-[color:var(--app-danger)]"
                                                      : "border-[color:var(--app-border)] bg-[color:var(--app-bg)] text-[color:var(--app-text)]"
                                            }`}
                                        >
                                            <span className="cg-mono mr-1.5 select-none text-[12px] opacity-70">
                                                {isUser ? "you>" : "agent>"}
                                            </span>
                                            <span className="cg-body">{message.content}</span>
                                        </div>

                                        {!isUser && Array.isArray(message.sources) && message.sources.length > 0 ? (
                                            <div className="mt-2 flex flex-wrap gap-1.5">
                                                {message.sources.map((source) => (
                                                    <span
                                                        key={source}
                                                        className="cg-mono rounded-full border border-[color:var(--app-border)] px-2.5 py-0.5 text-[11px] text-[color:var(--app-muted)]"
                                                    >
                                                        {source}
                                                    </span>
                                                ))}
                                            </div>
                                        ) : null}
                                    </div>
                                );
                            })}

                            {isThinking ? (
                                <div className="max-w-[75%] rounded-lg border border-[color:var(--app-border)] bg-[color:var(--app-bg)] px-4 py-3">
                                    <span className="cg-mono text-[13px] text-[color:var(--app-accent)]">
                                        $ {TRACE_STEPS[traceIndex]}
                                    </span>
                                </div>
                            ) : null}

                            {isAnalyzingJD ? (
                                <div className="max-w-[75%] rounded-lg border border-[color:var(--app-border)] bg-[color:var(--app-bg)] px-4 py-3">
                                    <span className="cg-mono text-[13px] text-[color:var(--app-accent)]">
                                        $ analyzing resume against job description…
                                    </span>
                                </div>
                            ) : null}
                        </div>

                        <div className="border-t border-[color:var(--app-border)] p-3.5 sm:p-4">
                            <div className="flex items-center gap-2 rounded-lg border border-[color:var(--app-border)] bg-[color:var(--app-bg)] px-3.5 py-3">
                                <span className="cg-mono cg-cursor shrink-0 text-[14px] text-[color:var(--app-accent)]">
                                    &gt;
                                </span>
                                <input
                                    type="text"
                                    value={draftMessage}
                                    onChange={(event) => setDraftMessage(event.target.value)}
                                    onKeyDown={(event) => {
                                        if (event.key === "Enter") {
                                            event.preventDefault();
                                            handleSendMessage();
                                        }
                                    }}
                                    placeholder="what are the top gaps for a backend role?"
                                    className="cg-mono min-w-0 flex-1 bg-transparent text-[14px] text-[color:var(--app-text)] outline-none placeholder:text-[color:var(--app-muted)]"
                                />
                                <button
                                    type="button"
                                    onClick={handleSendMessage}
                                    disabled={isThinking || !draftMessage.trim()}
                                    className="grid h-8 w-8 shrink-0 place-items-center rounded-md bg-[color:var(--app-text)] text-[color:var(--app-bg)] transition hover:-translate-y-0.5 disabled:opacity-40 disabled:hover:translate-y-0"
                                >
                                    <FiArrowRight className="text-sm" />
                                </button>
                            </div>
                        </div>
                    </section>
                </main>

                {/* STATUS BAR */}
                <footer className="cg-mono relative flex flex-wrap items-center gap-x-5 gap-y-1 border-t border-[color:var(--app-border)] bg-[color:var(--app-surface)] px-4 py-2.5 text-[12px] text-[color:var(--app-muted)] sm:px-8">
                    <span className="flex items-center gap-1.5">
                        <FiWifi className="text-[13px] text-[color:var(--app-accent)]" />
                        online
                    </span>
                    <span>chunks: {chunkCount}</span>
                    <span>model: career-agent-v1</span>
                    <span>latency: {lastLatencyMs !== null ? `${lastLatencyMs}ms` : "—"}</span>
                    <span className="ml-auto hidden sm:inline">theme: {isThemeFlipped ? "light" : "dark"}</span>
                </footer>

                <input
                    ref={fileInputRef}
                    type="file"
                    accept="application/pdf,.pdf"
                    className="hidden"
                    onChange={handleUploadChange}
                />
            </div>
        </div>
    );
}
