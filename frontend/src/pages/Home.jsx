import { useEffect, useRef, useState } from "react";
import { FiRotateCcw, FiTerminal } from "react-icons/fi";

import ChatInput from "../components/chat/ChatInput";
import Message from "../components/chat/Message";
import ExplorerSidebar from "../components/layout/ExplorerSidebar";
import Navbar from "../components/layout/Navbar";
import { analyzeJD, improveResume, sendCareerQuestion, uploadResume } from "../services/api";

const MAX_PDF_BYTES = 5 * 1024 * 1024;

const TRACE_STEPS = [
    "embedding query…",
    "searching resume index…",
    "ranking chunks…",
    "composing grounded response…",
];

const STARTER_PROMPTS = [
    "Summarize my strongest technical experience",
    "What gaps show up for a senior backend role?",
    "How can I make my bullet points more impact-driven?",
];

const INITIAL_MESSAGES = [
    {
        id: "welcome",
        role: "assistant",
        content:
            "Upload a PDF resume on the left, then ask a direct question. Every reply is grounded in the chunks retrieved from your document, with chunk counts and latency traced above each answer.",
    },
];

export default function Home() {
    const [draftMessage, setDraftMessage] = useState("");
    const [messages, setMessages] = useState(INITIAL_MESSAGES);
    const [resumeFile, setResumeFile] = useState(null);
    const [docId, setDocId] = useState(null);
    const [indexedFilename, setIndexedFilename] = useState(null);
    const [uploadStatus, setUploadStatus] = useState("waiting for a PDF");
    const [chunkCount, setChunkCount] = useState(0);
    const [isUploading, setIsUploading] = useState(false);
    const [isThinking, setIsThinking] = useState(false);
    const [traceIndex, setTraceIndex] = useState(0);
    const [lastLatencyMs, setLastLatencyMs] = useState(null);
    const [errorMessage, setErrorMessage] = useState("");
    const [isThemeFlipped, setIsThemeFlipped] = useState(
        () => localStorage.getItem("resume-lens-theme") === "light",
    );

    const [jdText, setJdText] = useState("");
    const [isAnalyzingJD, setIsAnalyzingJD] = useState(false);
    const [isImproving, setIsImproving] = useState(false);

    const fileInputRef = useRef(null);
    const scrollRef = useRef(null);

    const isIndexed = Boolean(resumeFile);
    const hasUserConversation = messages.some((message) => message.role === "user");

    useEffect(() => {
        const theme = isThemeFlipped ? "light" : "dark";
        document.documentElement.dataset.theme = theme;
        localStorage.setItem("resume-lens-theme", theme);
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
        scrollRef.current?.scrollTo({
            top: scrollRef.current.scrollHeight,
            behavior: "smooth",
        });
    }, [messages, isThinking, isAnalyzingJD, isImproving]);

    const handleUploadClick = () => {
        fileInputRef.current?.click();
    };

    const processFileUpload = async (selectedFile) => {
        if (!selectedFile) return;

        if (!selectedFile.name.toLowerCase().endsWith(".pdf")) {
            setErrorMessage("Only PDF files are allowed.");
            return;
        }

        if (selectedFile.size > MAX_PDF_BYTES) {
            setErrorMessage("File exceeds the 5 MB size limit.");
            return;
        }

        setErrorMessage("");
        setIsUploading(true);

        try {
            const response = await uploadResume(selectedFile);
            setResumeFile(selectedFile);
            setDocId(response.doc_id ?? null);
            setIndexedFilename(response.filename);
            setChunkCount(response.chunks ?? 0);
            setUploadStatus(`indexed · ${response.chunks ?? 0} chunks ready`);
            setMessages((current) => [
                ...current,
                {
                    id: `upload-${Date.now()}`,
                    role: "assistant",
                    content: `Indexed **${response.filename}** (${response.chunks ?? 0} chunks). Ask about role fit, skill gaps, or how to sharpen a project — or paste a job description in the sidebar to run a deterministic match.`,
                },
            ]);
        } catch (uploadError) {
            setErrorMessage(
                uploadError?.response?.data?.detail ||
                    "Upload failed. Check that the backend and Qdrant are running.",
            );
            setUploadStatus("upload failed");
        } finally {
            setIsUploading(false);
        }
    };

    const handleUploadChange = async (event) => {
        const selectedFile = event.target.files?.[0];
        event.target.value = "";
        await processFileUpload(selectedFile);
    };

    const submitQuestion = async (questionText) => {
        const trimmedQuestion = questionText.trim();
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
            const response = await sendCareerQuestion(trimmedQuestion, docId, indexedFilename);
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
                    content:
                        chatError?.response?.data?.detail ||
                        "Couldn't reach the backend agent. Try again in a moment.",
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
            const result = await analyzeJD(indexedFilename, trimmedJD, docId);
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
                    content:
                        jdError?.response?.data?.detail || "JD analysis failed. Try again.",
                    isError: true,
                },
            ]);
        } finally {
            setIsAnalyzingJD(false);
        }
    };

    const handleImproveResume = async () => {
        if (isImproving) return;

        if (!indexedFilename && !docId) {
            setErrorMessage("Upload a resume before running a structured review.");
            return;
        }

        setErrorMessage("");
        setIsImproving(true);
        setMessages((current) => [
            ...current,
            {
                id: `user-improve-${Date.now()}`,
                role: "user",
                content: "Review my resume and suggest prioritized improvements.",
            },
        ]);

        try {
            const result = await improveResume(docId, indexedFilename);
            setMessages((current) => [
                ...current,
                {
                    id: `assistant-improve-${Date.now()}`,
                    role: "assistant",
                    type: "improve-result",
                    data: result,
                },
            ]);
        } catch (improveError) {
            setMessages((current) => [
                ...current,
                {
                    id: `assistant-improve-error-${Date.now()}`,
                    role: "assistant",
                    content:
                        improveError?.response?.data?.detail || "Resume review failed. Try again.",
                    isError: true,
                },
            ]);
        } finally {
            setIsImproving(false);
        }
    };

    const handleClearChat = () => {
        setMessages(INITIAL_MESSAGES);
        setLastLatencyMs(null);
    };

    const consoleStatus = isThinking
        ? "thinking"
        : isAnalyzingJD
          ? "analyzing jd"
          : isImproving
            ? "reviewing"
            : isUploading
              ? "indexing"
              : "ready";

    return (
        <div className="relative flex min-h-screen flex-col bg-[color:var(--app-bg)] text-[color:var(--app-text)] lg:h-screen lg:overflow-hidden">
            {/* Subtle warm radial glow behind workspace */}
            <div className="pointer-events-none fixed inset-x-0 top-0 h-72 bg-[radial-gradient(ellipse_at_top,var(--app-accent-soft),transparent_70%)] opacity-75" />

            <Navbar
                isThemeFlipped={isThemeFlipped}
                onThemeToggle={() => setIsThemeFlipped((current) => !current)}
                onUploadClick={handleUploadClick}
                indexedFilename={indexedFilename}
                isUploading={isUploading}
            />

            <main className="relative mx-auto grid min-h-0 w-full max-w-[1280px] flex-1 gap-4 px-4 py-4 sm:px-6 lg:grid-cols-[336px_minmax(0,1fr)] lg:px-8 lg:py-5">
                <ExplorerSidebar
                    resumeFile={resumeFile}
                    chunkCount={chunkCount}
                    uploadStatus={uploadStatus}
                    isUploading={isUploading}
                    isIndexed={isIndexed}
                    jdText={jdText}
                    onJdTextChange={setJdText}
                    isAnalyzingJD={isAnalyzingJD}
                    onAnalyzeJD={handleAnalyzeJD}
                    isImproving={isImproving}
                    onImproveResume={handleImproveResume}
                    onUploadClick={handleUploadClick}
                    onFileDrop={processFileUpload}
                    errorMessage={errorMessage}
                    onDismissError={() => setErrorMessage("")}
                />

                {/* CONSOLE / CHAT PANEL */}
                <section className="flex min-h-[560px] flex-col overflow-hidden rounded-xl border border-[color:var(--app-border)] bg-[color:var(--app-surface)] lg:min-h-0">
                    {/* Console Header */}
                    <div className="flex shrink-0 items-center justify-between gap-3 border-b border-[color:var(--app-border)] px-4 py-2.5 sm:px-5">
                        <div className="flex min-w-0 items-center gap-2">
                            <FiTerminal className="shrink-0 text-[13.5px] text-[color:var(--app-accent)]" />
                            <span className="font-claude-mono truncate text-[12px] text-[color:var(--app-muted)]">
                                ~/resume-lens/{indexedFilename ?? "session.log"}
                            </span>
                        </div>

                        <div className="flex items-center gap-2">
                            {hasUserConversation ? (
                                <button
                                    type="button"
                                    onClick={handleClearChat}
                                    className="font-claude-mono inline-flex items-center gap-1.5 rounded-md border border-[color:var(--app-border)] px-2 py-1 text-[11px] text-[color:var(--app-muted)] transition hover:border-[color:var(--app-border-strong)] hover:bg-[color:var(--app-surface-2)] hover:text-[color:var(--app-text)]"
                                >
                                    <FiRotateCcw className="text-[11px]" />
                                    <span className="hidden sm:inline">clear</span>
                                </button>
                            ) : null}

                            <div className="font-claude-mono inline-flex items-center gap-1.5 rounded-md border border-[color:var(--app-border)] bg-[color:var(--app-surface-2)] px-2 py-1 text-[10.5px] uppercase tracking-[0.14em] text-[color:var(--app-muted)]">
                                <span
                                    className={`h-1.5 w-1.5 rounded-full ${
                                        isThinking || isAnalyzingJD || isImproving || isUploading
                                            ? "rl-led bg-[color:var(--app-accent)]"
                                            : "bg-[color:var(--app-success)]"
                                    }`}
                                />
                                <span>{consoleStatus}</span>
                            </div>
                        </div>
                    </div>

                    {/* Message Feed */}
                    <div
                        ref={scrollRef}
                        className="rl-scroll flex-1 space-y-4 overflow-y-auto px-4 py-4 sm:px-5"
                    >
                        {messages.map((message) => (
                            <Message key={message.id} message={message} />
                        ))}

                        {!hasUserConversation ? (
                            <div className="pt-1">
                                <p className="font-claude-mono mb-2 text-[11px] uppercase tracking-[0.14em] text-[color:var(--app-muted-2)]">
                                    try asking
                                </p>
                                <div className="flex flex-wrap gap-2">
                                    {STARTER_PROMPTS.map((prompt) => (
                                        <button
                                            key={prompt}
                                            type="button"
                                            disabled={isThinking}
                                            onClick={() => submitQuestion(prompt)}
                                            className="font-claude-sans rounded-lg border border-[color:var(--app-border)] bg-[color:var(--app-bg)]/80 px-3 py-1.5 text-left text-[12.5px] text-[color:var(--app-muted)] transition hover:border-[color:var(--app-accent)]/60 hover:bg-[color:var(--app-accent-soft)] hover:text-[color:var(--app-text)] disabled:opacity-50"
                                        >
                                            {prompt}
                                        </button>
                                    ))}
                                </div>
                            </div>
                        ) : null}

                        {isThinking ? (
                            <div className="max-w-[80%] rounded-xl border border-[color:var(--app-border)] bg-[color:var(--app-bg)]/85 px-4 py-3">
                                <div className="font-claude-mono flex items-center gap-2.5 text-[12.5px] text-[color:var(--app-accent)]">
                                    <span className="rl-spark-spin inline-block text-[14px]">✻</span>
                                    <span>{TRACE_STEPS[traceIndex]}</span>
                                </div>
                            </div>
                        ) : null}

                        {isAnalyzingJD ? (
                            <div className="max-w-[80%] rounded-xl border border-[color:var(--app-border)] bg-[color:var(--app-bg)]/85 px-4 py-3">
                                <div className="font-claude-mono flex items-center gap-2.5 text-[12.5px] text-[color:var(--app-accent)]">
                                    <span className="rl-spark-spin inline-block text-[14px]">✻</span>
                                    <span>comparing resume against job description…</span>
                                </div>
                            </div>
                        ) : null}

                        {isImproving ? (
                            <div className="max-w-[80%] rounded-xl border border-[color:var(--app-border)] bg-[color:var(--app-bg)]/85 px-4 py-3">
                                <div className="font-claude-mono flex items-center gap-2.5 text-[12.5px] text-[color:var(--app-accent)]">
                                    <span className="rl-spark-spin inline-block text-[14px]">✻</span>
                                    <span>reviewing resume sections and scoring impact…</span>
                                </div>
                            </div>
                        ) : null}
                    </div>

                    <ChatInput
                        value={draftMessage}
                        onChange={setDraftMessage}
                        onSubmit={() => submitQuestion(draftMessage)}
                        disabled={isThinking}
                        placeholder={
                            isIndexed
                                ? "Ask anything about your resume or role fit…"
                                : "Upload a PDF resume, or ask a general question…"
                        }
                    />
                </section>
            </main>

            {/* CLAUDE CODE STATUSLINE */}
            <footer className="font-claude-mono relative shrink-0 border-t border-[color:var(--app-border)] bg-[color:var(--app-surface)] px-4 py-2 text-[11px] text-[color:var(--app-muted)] sm:px-8">
                <div className="mx-auto flex max-w-[1280px] flex-wrap items-center gap-x-5 gap-y-1">
                    <span className="flex items-center gap-1.5">
                        <span
                            className={`h-1.5 w-1.5 rounded-full ${
                                isIndexed
                                    ? "bg-[color:var(--app-success)]"
                                    : "bg-[color:var(--app-accent)]"
                            }`}
                        />
                        {isIndexed ? "indexed" : "awaiting pdf"}
                    </span>
                    <span>chunks: {chunkCount}</span>
                    <span>
                        latency: {lastLatencyMs !== null ? `${lastLatencyMs}ms` : "—"}
                    </span>
                    <span className="ml-auto hidden sm:inline">
                        font: Newsreader · Inter · JetBrains Mono | theme:{" "}
                        {isThemeFlipped ? "light" : "dark"}
                    </span>
                </div>
            </footer>

            <input
                ref={fileInputRef}
                type="file"
                accept="application/pdf,.pdf"
                className="hidden"
                onChange={handleUploadChange}
            />
        </div>
    );
}
