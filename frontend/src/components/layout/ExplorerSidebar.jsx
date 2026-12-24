import { useState } from "react";
import {
    FiArrowRight,
    FiCheckCircle,
    FiFileText,
    FiShield,
    FiTarget,
    FiTrash2,
    FiUploadCloud,
    FiX,
    FiZap,
} from "react-icons/fi";

export default function ExplorerSidebar({
    indexedFilename,
    chunkCount,
    uploadStatus,
    isUploading,
    isDeleting,
    isIndexed,
    jdText,
    onJdTextChange,
    isAnalyzingJD,
    onAnalyzeJD,
    isImproving,
    onImproveResume,
    onUploadClick,
    onTrySample,
    onDeleteData,
    onFileDrop,
    errorMessage,
    onDismissError,
}) {
    const [isDragging, setIsDragging] = useState(false);

    const handleDragOver = (event) => {
        event.preventDefault();
        event.stopPropagation();
        if (!isDragging) setIsDragging(true);
    };

    const handleDragLeave = (event) => {
        event.preventDefault();
        event.stopPropagation();
        if (event.currentTarget.contains(event.relatedTarget)) return;
        setIsDragging(false);
    };

    const handleDrop = (event) => {
        event.preventDefault();
        event.stopPropagation();
        setIsDragging(false);
        const droppedFile = event.dataTransfer?.files?.[0];
        if (droppedFile) {
            onFileDrop(droppedFile);
        }
    };

    return (
        <aside className="rl-scroll flex flex-col gap-3.5 rounded-xl border border-[color:var(--app-border)] bg-[color:var(--app-surface)] p-4 lg:overflow-y-auto">
            {/* Editorial heading */}
            <div>
                <p className="font-claude-mono text-[10.5px] font-medium uppercase tracking-[0.18em] text-[color:var(--app-muted)]">
                    explorer / workspace
                </p>
                <h1 className="font-claude-serif mt-1.5 text-[1.65rem] font-medium leading-tight tracking-tight text-[color:var(--app-text)]">
                    Ask your resume
                    <span className="font-claude-mono text-[color:var(--app-accent)]">.</span>
                </h1>
                <p className="font-claude-sans mt-2 text-[13.5px] leading-relaxed text-[color:var(--app-muted)]">
                    Index a PDF resume to query project framing, role fit, gaps, and deterministic JD overlap.
                </p>
            </div>

            {/* Drag & drop / upload box */}
            <div className="space-y-2">
                <button
                    type="button"
                    onClick={onUploadClick}
                    onDragEnter={handleDragOver}
                    onDragOver={handleDragOver}
                    onDragLeave={handleDragLeave}
                    onDrop={handleDrop}
                    disabled={isUploading}
                    className={`group flex w-full items-center gap-3 rounded-xl border border-dashed px-3.5 py-3 text-left transition disabled:opacity-60 ${
                        isDragging
                            ? "border-[color:var(--app-accent)] bg-[color:var(--app-accent-soft)]"
                            : "border-[color:var(--app-border-strong)] bg-[color:var(--app-surface-2)]/70 hover:border-[color:var(--app-accent)] hover:bg-[color:var(--app-accent-soft)]"
                    }`}
                >
                    <div className="grid h-9 w-9 shrink-0 place-items-center rounded-lg bg-[color:var(--app-accent)] text-[color:var(--app-accent-fg)] shadow-xs transition group-hover:scale-[1.03]">
                        <FiUploadCloud className="text-[16px]" />
                    </div>
                    <div className="min-w-0 flex-1">
                        <p className="font-claude-mono text-[12.5px] font-medium text-[color:var(--app-text)]">
                            {isUploading ? "indexing pdf…" : isDragging ? "drop pdf here" : isIndexed ? "replace resume.pdf" : "+ add resume.pdf"}
                        </p>
                        <p className="font-claude-sans mt-0.5 truncate text-[12px] text-[color:var(--app-muted)]">
                            PDF only · max 5 MB
                        </p>
                    </div>
                    <FiArrowRight className="shrink-0 text-sm text-[color:var(--app-muted)] transition group-hover:translate-x-0.5 group-hover:text-[color:var(--app-accent)]" />
                </button>

                <button
                    type="button"
                    onClick={onTrySample}
                    disabled={isUploading}
                    className="font-claude-mono flex w-full items-center justify-center gap-1.5 rounded-lg border border-[color:var(--app-border)] bg-[color:var(--app-bg)]/70 px-3 py-1.5 text-[11.5px] font-medium text-[color:var(--app-muted)] transition hover:border-[color:var(--app-accent)]/60 hover:bg-[color:var(--app-accent-soft)] hover:text-[color:var(--app-text)] disabled:opacity-50"
                >
                    <FiZap className="text-[12px] text-[color:var(--app-accent)]" />
                    <span>try with a sample resume</span>
                </button>
            </div>

            {/* Indexed file status */}
            <div className="rounded-xl border border-[color:var(--app-border)] bg-[color:var(--app-bg)]/60 p-3">
                <div className="flex items-center justify-between gap-2">
                    <span className="font-claude-mono text-[10.5px] font-medium uppercase tracking-[0.16em] text-[color:var(--app-muted)]">
                        active document
                    </span>
                    {isIndexed ? (
                        <span className="font-claude-mono rounded-md bg-[color:var(--app-success-soft)] px-1.5 py-0.5 text-[10.5px] font-medium text-[color:var(--app-success)]">
                            {chunkCount} chunks
                        </span>
                    ) : null}
                </div>

                <div className="mt-2 flex items-center gap-2 rounded-lg border border-[color:var(--app-border)] bg-[color:var(--app-surface)] px-2.5 py-2">
                    <span
                        className={`h-1.5 w-1.5 shrink-0 rounded-full ${
                            isIndexed ? "rl-led bg-[color:var(--app-success)]" : "bg-[color:var(--app-muted-2)]"
                        }`}
                    />
                    <FiFileText className="shrink-0 text-[13.5px] text-[color:var(--app-muted)]" />
                    <span className="font-claude-mono truncate text-[12.5px] text-[color:var(--app-text)]">
                        {indexedFilename ?? "no_resume_loaded.pdf"}
                    </span>
                </div>
                <p className="font-claude-mono mt-1.5 truncate text-[11px] text-[color:var(--app-muted)]">
                    {uploadStatus}
                </p>

                <div className="mt-2.5 flex flex-col gap-1.5">
                    <button
                        type="button"
                        onClick={onImproveResume}
                        disabled={isImproving || !isIndexed}
                        className="font-claude-mono flex w-full items-center justify-center gap-2 rounded-lg border border-[color:var(--app-border-strong)] bg-[color:var(--app-surface)] px-3 py-1.5 text-[12px] font-medium text-[color:var(--app-text)] transition hover:border-[color:var(--app-accent)] hover:bg-[color:var(--app-accent-soft)] disabled:cursor-not-allowed disabled:opacity-40"
                    >
                        <FiCheckCircle className="text-[13px] text-[color:var(--app-accent)]" />
                        <span>{isImproving ? "reviewing resume…" : "review & score resume"}</span>
                    </button>

                    {isIndexed ? (
                        <button
                            type="button"
                            onClick={onDeleteData}
                            disabled={isDeleting || isUploading}
                            className="font-claude-mono flex w-full items-center justify-center gap-1.5 rounded-lg border border-[color:var(--app-danger)]/30 bg-[color:var(--app-danger-soft)] px-3 py-1.5 text-[11.5px] font-medium text-[color:var(--app-danger)] transition hover:border-[color:var(--app-danger)]/60 disabled:opacity-40"
                        >
                            <FiTrash2 className="text-[12px]" />
                            <span>{isDeleting ? "deleting…" : "delete my data"}</span>
                        </button>
                    ) : null}
                </div>
            </div>

            {/* JD Match */}
            <div className="rounded-xl border border-[color:var(--app-border)] bg-[color:var(--app-bg)]/60 p-3">
                <div className="flex items-center justify-between gap-2">
                    <span className="font-claude-mono text-[10.5px] font-medium uppercase tracking-[0.16em] text-[color:var(--app-muted)]">
                        jd match
                    </span>
                    {jdText.trim() ? (
                        <button
                            type="button"
                            onClick={() => onJdTextChange("")}
                            className="font-claude-mono text-[10.5px] text-[color:var(--app-muted)] transition hover:text-[color:var(--app-text)]"
                        >
                            clear
                        </button>
                    ) : null}
                </div>

                <textarea
                    value={jdText}
                    onChange={(event) => onJdTextChange(event.target.value)}
                    placeholder="Paste a job description to score skill overlap and get tailored reframe tips…"
                    rows={5}
                    disabled={isAnalyzingJD}
                    className="font-claude-sans rl-scroll mt-2 w-full resize-none rounded-lg border border-[color:var(--app-border)] bg-[color:var(--app-surface)] px-3 py-2.5 text-[13px] leading-relaxed text-[color:var(--app-text)] outline-none transition placeholder:text-[color:var(--app-muted-2)] focus:border-[color:var(--app-accent)] disabled:opacity-60"
                />

                <button
                    type="button"
                    onClick={onAnalyzeJD}
                    disabled={isAnalyzingJD || !jdText.trim() || !isIndexed}
                    className="font-claude-mono mt-2.5 flex w-full items-center justify-center gap-2 rounded-lg bg-[color:var(--app-accent)] px-3 py-2 text-[12.5px] font-semibold text-[color:var(--app-accent-fg)] transition hover:bg-[color:var(--app-accent-hover)] disabled:cursor-not-allowed disabled:opacity-40"
                >
                    <FiTarget className="text-[14px]" />
                    <span>{isAnalyzingJD ? "analyzing fit…" : "analyze jd fit"}</span>
                </button>

                {!isIndexed ? (
                    <p className="font-claude-mono mt-1.5 text-[11px] text-[color:var(--app-muted)]">
                        upload a resume PDF to enable JD analysis
                    </p>
                ) : null}
            </div>

            {/* Privacy & retention note */}
            <div className="mt-auto space-y-1.5 rounded-xl border border-[color:var(--app-border)] bg-[color:var(--app-bg)]/40 p-3">
                <div className="flex items-center gap-1.5">
                    <FiShield className="shrink-0 text-[12.5px] text-[color:var(--app-accent)]" />
                    <p className="font-claude-mono text-[10.5px] font-medium uppercase tracking-[0.16em] text-[color:var(--app-muted)]">
                        privacy &amp; session
                    </p>
                </div>
                <p className="font-claude-sans text-[11.5px] leading-relaxed text-[color:var(--app-muted)]">
                    Each upload gets a private <code className="font-claude-mono text-[10.5px]">doc_id</code> stored in your browser. Vectors auto-expire from Qdrant after 24h (or anytime via Delete). Prompts and resume text are sent to the configured LLM (Groq/HF) to generate answers.
                </p>
            </div>

            {errorMessage ? (
                <div className="font-claude-mono flex items-start justify-between gap-2 rounded-xl border border-[color:var(--app-danger)]/35 bg-[color:var(--app-danger-soft)] px-3 py-2.5 text-[12px] text-[color:var(--app-danger)]">
                    <span className="leading-relaxed">error: {errorMessage}</span>
                    <button
                        type="button"
                        onClick={onDismissError}
                        aria-label="Dismiss error"
                        className="shrink-0 rounded p-0.5 opacity-80 transition hover:opacity-100"
                    >
                        <FiX className="text-sm" />
                    </button>
                </div>
            ) : null}
        </aside>
    );
}
