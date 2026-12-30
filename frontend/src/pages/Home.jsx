import { useEffect, useRef, useState } from "react";
import { FiLoader, FiMessageSquare, FiRotateCcw } from "react-icons/fi";

import ChatInput from "../components/chat/ChatInput";
import Message from "../components/chat/Message";
import ExplorerSidebar from "../components/layout/ExplorerSidebar";
import Navbar from "../components/layout/Navbar";
import {
    analyzeJD,
    checkHealth,
    deleteDocument,
    extractErrorMessage,
    getDocumentStatus,
    improveResume,
    sendCareerQuestion,
    uploadResume,
} from "../services/api";

const MAX_PDF_BYTES = 5 * 1024 * 1024;

const STORAGE_DOC_ID_KEY = "resumelens-doc-id";
const STORAGE_FILENAME_KEY = "resumelens-filename";
const STORAGE_CHUNKS_KEY = "resumelens-chunks";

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
            "Upload your PDF resume on the left (or click **Or try with a sample resume**), then ask any question about your experience, role fit, or wording.",
    },
];

function clearStoredSession() {
    localStorage.removeItem(STORAGE_DOC_ID_KEY);
    localStorage.removeItem(STORAGE_FILENAME_KEY);
    localStorage.removeItem(STORAGE_CHUNKS_KEY);
}

export default function Home() {
    const [draftMessage, setDraftMessage] = useState("");
    const [messages, setMessages] = useState(INITIAL_MESSAGES);
    const [docId, setDocId] = useState(() => localStorage.getItem(STORAGE_DOC_ID_KEY) || null);
    const [indexedFilename, setIndexedFilename] = useState(
        () => localStorage.getItem(STORAGE_FILENAME_KEY) || null,
    );
    const [chunkCount, setChunkCount] = useState(() => {
        const saved = Number(localStorage.getItem(STORAGE_CHUNKS_KEY));
        return Number.isFinite(saved) && saved > 0 ? saved : 0;
    });
    const [uploadStatus, setUploadStatus] = useState(() => {
        const savedId = localStorage.getItem(STORAGE_DOC_ID_KEY);
        return savedId ? "Restored from your previous session" : "";
    });
    const [isUploading, setIsUploading] = useState(false);
    const [isDeleting, setIsDeleting] = useState(false);
    const [isThinking, setIsThinking] = useState(false);
    const [errorMessage, setErrorMessage] = useState("");
    const [serverState, setServerState] = useState("checking"); // checking | waking | online | offline
    const [isDarkTheme, setIsDarkTheme] = useState(
        () => localStorage.getItem("resume-lens-theme") === "dark",
    );

    const [jdText, setJdText] = useState("");
    const [isAnalyzingJD, setIsAnalyzingJD] = useState(false);
    const [isImproving, setIsImproving] = useState(false);

    const fileInputRef = useRef(null);
    const scrollRef = useRef(null);

    const isIndexed = Boolean(docId || indexedFilename);
    const hasUserConversation = messages.some((message) => message.role === "user");

    useEffect(() => {
        const theme = isDarkTheme ? "dark" : "light";
        document.documentElement.dataset.theme = theme;
        localStorage.setItem("resume-lens-theme", theme);
    }, [isDarkTheme]);

    useEffect(() => {
        const controller = new AbortController();
        const wakingTimer = setTimeout(() => {
            setServerState((current) => (current === "checking" ? "waking" : current));
        }, 2000);

        checkHealth(controller.signal)
            .then(async () => {
                clearTimeout(wakingTimer);
                setServerState("online");

                const savedDocId = localStorage.getItem(STORAGE_DOC_ID_KEY);
                if (savedDocId) {
                    try {
                        const meta = await getDocumentStatus(savedDocId);
                        setDocId(meta.doc_id);
                        setIndexedFilename(meta.filename);
                        setChunkCount(meta.chunks ?? 0);
                        setUploadStatus("Ready for questions and reviews");
                    } catch {
                        clearStoredSession();
                        setDocId(null);
                        setIndexedFilename(null);
                        setChunkCount(0);
                        setUploadStatus("Previous session expired");
                    }
                }
            })
            .catch(() => {
                clearTimeout(wakingTimer);
                if (!controller.signal.aborted) {
                    setServerState("offline");
                }
            });

        return () => {
            clearTimeout(wakingTimer);
            controller.abort();
        };
    }, []);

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
            const nextDocId = response.doc_id ?? null;
            const nextFilename = response.filename;
            const nextChunks = response.chunks ?? 0;

            setDocId(nextDocId);
            setIndexedFilename(nextFilename);
            setChunkCount(nextChunks);
            setUploadStatus("Ready for questions and reviews");
            setServerState("online");

            if (nextDocId) {
                localStorage.setItem(STORAGE_DOC_ID_KEY, nextDocId);
            }
            if (nextFilename) {
                localStorage.setItem(STORAGE_FILENAME_KEY, nextFilename);
            }
            localStorage.setItem(STORAGE_CHUNKS_KEY, String(nextChunks));

            setMessages((current) => [
                ...current,
                {
                    id: `upload-${Date.now()}`,
                    role: "assistant",
                    content: `Uploaded **${nextFilename}**. You can ask questions about your experience, click **Score & Review**, or paste a job description to check your match.`,
                },
            ]);
        } catch (uploadError) {
            setErrorMessage(
                extractErrorMessage(
                    uploadError,
                    "Upload failed. Please check that the server is running and try again.",
                ),
            );
            setUploadStatus("Upload failed");
        } finally {
            setIsUploading(false);
        }
    };

    const handleUploadChange = async (event) => {
        const selectedFile = event.target.files?.[0];
        event.target.value = "";
        await processFileUpload(selectedFile);
    };

    const handleTrySample = async () => {
        if (isUploading) return;
        setErrorMessage("");
        try {
            const res = await fetch("/sample_resume.pdf");
            if (!res.ok) {
                throw new Error("Could not load sample resume PDF.");
            }
            const blob = await res.blob();
            const sampleFile = new File([blob], "sample_backend_resume.pdf", {
                type: "application/pdf",
            });
            await processFileUpload(sampleFile);
        } catch (err) {
            setErrorMessage(err?.message || "Failed to load sample resume.");
        }
    };

    const handleDeleteData = async () => {
        if (!docId || isDeleting) return;
        setErrorMessage("");
        setIsDeleting(true);
        try {
            await deleteDocument(docId);
            clearStoredSession();
            setDocId(null);
            setIndexedFilename(null);
            setChunkCount(0);
            setJdText("");
            setUploadStatus("Resume data removed");
            setMessages((current) => [
                ...current,
                {
                    id: `deleted-${Date.now()}`,
                    role: "assistant",
                    content: "Removed your resume data and cleared this session.",
                },
            ]);
        } catch (deleteError) {
            setErrorMessage(
                extractErrorMessage(deleteError, "Could not delete document from server."),
            );
        } finally {
            setIsDeleting(false);
        }
    };

    const submitQuestion = async (questionText) => {
        const trimmedQuestion = questionText.trim();
        if (!trimmedQuestion || isThinking) return;

        const historyPayload = messages
            .filter(
                (msg) =>
                    msg.id !== "welcome" &&
                    !msg.isError &&
                    typeof msg.content === "string" &&
                    msg.content.trim().length > 0,
            )
            .slice(-6)
            .map((msg) => ({ role: msg.role, content: msg.content }));

        setErrorMessage("");
        setDraftMessage("");
        setMessages((current) => [
            ...current,
            { id: `user-${Date.now()}`, role: "user", content: trimmedQuestion },
        ]);
        setIsThinking(true);

        try {
            const response = await sendCareerQuestion(
                trimmedQuestion,
                docId,
                indexedFilename,
                historyPayload,
            );

            setMessages((current) => [
                ...current,
                {
                    id: `assistant-${Date.now()}`,
                    role: "assistant",
                    content: response.answer,
                    sources: response.sources ?? [],
                },
            ]);
        } catch (chatError) {
            setMessages((current) => [
                ...current,
                {
                    id: `assistant-error-${Date.now()}`,
                    role: "assistant",
                    content: extractErrorMessage(
                        chatError,
                        "Something went wrong reaching the server. Please try again.",
                    ),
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

        if (!docId && !indexedFilename) {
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
                content: "Check how well my resume matches this job description.",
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
                    content: extractErrorMessage(jdError, "JD analysis failed. Try again."),
                    isError: true,
                },
            ]);
        } finally {
            setIsAnalyzingJD(false);
        }
    };

    const handleImproveResume = async () => {
        if (isImproving) return;

        if (!docId && !indexedFilename) {
            setErrorMessage("Upload a resume before running a review.");
            return;
        }

        setErrorMessage("");
        setIsImproving(true);
        setMessages((current) => [
            ...current,
            {
                id: `user-improve-${Date.now()}`,
                role: "user",
                content: "Review and score my resume.",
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
                    content: extractErrorMessage(improveError, "Resume review failed. Try again."),
                    isError: true,
                },
            ]);
        } finally {
            setIsImproving(false);
        }
    };

    const handleClearChat = () => {
        setMessages(INITIAL_MESSAGES);
    };

    const loadingText = isThinking
        ? "Reading your resume…"
        : isAnalyzingJD
          ? "Comparing resume and job description…"
          : isImproving
            ? "Scoring and reviewing your resume…"
            : null;

    return (
        <div className="flex min-h-screen flex-col bg-[color:var(--app-bg)] text-[color:var(--app-text)] lg:h-screen lg:overflow-hidden">
            <Navbar
                isDarkTheme={isDarkTheme}
                onThemeToggle={() => setIsDarkTheme((current) => !current)}
                onUploadClick={handleUploadClick}
                indexedFilename={indexedFilename}
                isUploading={isUploading}
            />

            {serverState === "waking" ? (
                <div className="border-b border-[color:var(--app-border)] bg-[color:var(--app-accent-soft)] px-4 py-2 text-center">
                    <p className="inline-flex items-center gap-2 text-xs font-medium text-[color:var(--app-accent)]">
                        <FiLoader className="animate-spin text-[13px]" />
                        <span>Waking up the server — this can take up to 30 seconds after idle.</span>
                    </p>
                </div>
            ) : null}

            <main className="mx-auto grid min-h-0 w-full max-w-[1240px] flex-1 gap-5 px-4 py-4 sm:px-6 lg:grid-cols-[336px_minmax(0,1fr)] lg:py-5">
                <ExplorerSidebar
                    indexedFilename={indexedFilename}
                    chunkCount={chunkCount}
                    uploadStatus={uploadStatus}
                    isUploading={isUploading}
                    isDeleting={isDeleting}
                    isIndexed={isIndexed}
                    jdText={jdText}
                    onJdTextChange={setJdText}
                    isAnalyzingJD={isAnalyzingJD}
                    onAnalyzeJD={handleAnalyzeJD}
                    isImproving={isImproving}
                    onImproveResume={handleImproveResume}
                    onUploadClick={handleUploadClick}
                    onTrySample={handleTrySample}
                    onDeleteData={handleDeleteData}
                    onFileDrop={processFileUpload}
                    errorMessage={errorMessage}
                    onDismissError={() => setErrorMessage("")}
                />

                {/* Chat Workspace */}
                <section className="flex min-h-[560px] flex-col overflow-hidden rounded-2xl border border-[color:var(--app-border)] bg-[color:var(--app-surface)] lg:min-h-0">
                    {/* Workspace Header */}
                    <div className="flex shrink-0 items-center justify-between gap-3 border-b border-[color:var(--app-border)] px-5 py-3">
                        <div className="flex min-w-0 items-center gap-2">
                            <FiMessageSquare className="shrink-0 text-[15px] text-[color:var(--app-muted-2)]" />
                            <h2 className="truncate text-sm font-semibold text-[color:var(--app-text)]">
                                Resume Assistant
                            </h2>
                            {serverState === "offline" ? (
                                <span className="rounded-full bg-[color:var(--app-danger-soft)] px-2 py-0.5 text-[11px] font-medium text-[color:var(--app-danger)]">
                                    Server offline
                                </span>
                            ) : null}
                        </div>

                        {hasUserConversation ? (
                            <button
                                type="button"
                                onClick={handleClearChat}
                                className="inline-flex items-center gap-1.5 rounded-lg border border-[color:var(--app-border)] px-2.5 py-1 text-xs font-medium text-[color:var(--app-muted)] transition hover:bg-[color:var(--app-surface-2)] hover:text-[color:var(--app-text)]"
                            >
                                <FiRotateCcw className="text-[12px]" />
                                <span>New chat</span>
                            </button>
                        ) : null}
                    </div>

                    {/* Message Feed */}
                    <div
                        ref={scrollRef}
                        className="rl-scroll flex-1 space-y-4 overflow-y-auto px-4 py-5 sm:px-6"
                    >
                        {messages.map((message) => (
                            <Message key={message.id} message={message} />
                        ))}

                        {!hasUserConversation ? (
                            <div className="pt-1">
                                <p className="mb-2 text-xs font-medium text-[color:var(--app-muted-2)]">
                                    Suggested questions
                                </p>
                                <div className="flex flex-wrap gap-2">
                                    {STARTER_PROMPTS.map((prompt) => (
                                        <button
                                            key={prompt}
                                            type="button"
                                            disabled={isThinking}
                                            onClick={() => submitQuestion(prompt)}
                                            className="rounded-xl border border-[color:var(--app-border)] bg-[color:var(--app-bg)]/60 px-3.5 py-2 text-left text-[13px] text-[color:var(--app-muted)] transition hover:border-[color:var(--app-accent)]/50 hover:bg-[color:var(--app-accent-soft)] hover:text-[color:var(--app-text)] disabled:opacity-50"
                                        >
                                            {prompt}
                                        </button>
                                    ))}
                                </div>
                            </div>
                        ) : null}

                        {loadingText ? (
                            <div className="inline-flex items-center gap-2.5 rounded-2xl border border-[color:var(--app-border)] bg-[color:var(--app-bg)]/60 px-4 py-2.5 text-[13px] text-[color:var(--app-muted)]">
                                <FiLoader className="animate-spin text-[14px] text-[color:var(--app-accent)]" />
                                <span>{loadingText}</span>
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
                                : "Upload a PDF resume, or ask a question…"
                        }
                    />
                </section>
            </main>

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
