import { useState } from "react";
import {
    FiCheckCircle,
    FiFileText,
    FiShield,
    FiTarget,
    FiTrash2,
    FiUploadCloud,
    FiX,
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
        <aside className="rl-scroll flex flex-col gap-4 rounded-2xl border border-[color:var(--app-border)] bg-[color:var(--app-surface)] p-4 lg:overflow-y-auto">
            {/* Header */}
            <div>
                <h1 className="font-display text-[1.5rem] font-medium leading-snug tracking-tight text-[color:var(--app-text)]">
                    Review your resume
                </h1>
                <p className="mt-1 text-[13.5px] leading-relaxed text-[color:var(--app-muted)]">
                    Upload a PDF to get a structured score, ask questions, or compare against a job description.
                </p>
            </div>

            {/* Upload area */}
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
                            : "border-[color:var(--app-border-strong)] bg-[color:var(--app-bg)]/60 hover:border-[color:var(--app-accent)] hover:bg-[color:var(--app-accent-soft)]"
                    }`}
                >
                    <div className="grid h-9 w-9 shrink-0 place-items-center rounded-lg bg-[color:var(--app-accent-soft)] text-[color:var(--app-accent)]">
                        <FiUploadCloud className="text-[17px]" />
                    </div>
                    <div className="min-w-0 flex-1">
                        <p className="text-[13.5px] font-medium text-[color:var(--app-text)]">
                            {isUploading
                                ? "Uploading resume…"
                                : isDragging
                                  ? "Drop PDF here"
                                  : isIndexed
                                    ? "Upload a different PDF"
                                    : "Upload resume PDF"}
                        </p>
                        <p className="mt-0.5 truncate text-xs text-[color:var(--app-muted-2)]">
                            Drag and drop or click · up to 5 MB
                        </p>
                    </div>
                </button>

                <button
                    type="button"
                    onClick={onTrySample}
                    disabled={isUploading}
                    className="w-full rounded-lg border border-[color:var(--app-border)] bg-[color:var(--app-surface)] px-3 py-1.5 text-center text-xs font-medium text-[color:var(--app-muted)] transition hover:border-[color:var(--app-border-strong)] hover:bg-[color:var(--app-surface-2)] hover:text-[color:var(--app-text)] disabled:opacity-50"
                >
                    Or try with a sample resume
                </button>
            </div>

            {/* Active Document */}
            <div className="rounded-xl border border-[color:var(--app-border)] bg-[color:var(--app-bg)]/50 p-3">
                <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-semibold text-[color:var(--app-text)]">
                        Active resume
                    </span>
                    {isIndexed && chunkCount > 0 ? (
                        <span className="rounded-full bg-[color:var(--app-success-soft)] px-2 py-0.5 text-[11px] font-medium text-[color:var(--app-success)]">
                            Ready ({chunkCount} sections)
                        </span>
                    ) : null}
                </div>

                <div className="mt-2 flex items-center gap-2 rounded-lg border border-[color:var(--app-border)] bg-[color:var(--app-surface)] px-2.5 py-2">
                    <FiFileText className="shrink-0 text-[14px] text-[color:var(--app-muted-2)]" />
                    <span className="truncate text-[13px] font-medium text-[color:var(--app-text)]">
                        {indexedFilename ?? "No resume uploaded"}
                    </span>
                </div>

                {uploadStatus ? (
                    <p className="mt-1.5 truncate text-[11.5px] text-[color:var(--app-muted-2)]">
                        {uploadStatus}
                    </p>
                ) : null}

                <div className="mt-3 flex items-center gap-2">
                    <button
                        type="button"
                        onClick={onImproveResume}
                        disabled={isImproving || !isIndexed}
                        className="flex flex-1 items-center justify-center gap-1.5 rounded-lg border border-[color:var(--app-border-strong)] bg-[color:var(--app-surface)] px-3 py-1.5 text-[12.5px] font-medium text-[color:var(--app-text)] transition hover:border-[color:var(--app-accent)] hover:bg-[color:var(--app-accent-soft)] disabled:cursor-not-allowed disabled:opacity-45"
                    >
                        <FiCheckCircle className="text-[13.5px] text-[color:var(--app-accent)]" />
                        <span>{isImproving ? "Reviewing…" : "Score & Review"}</span>
                    </button>

                    {isIndexed ? (
                        <button
                            type="button"
                            onClick={onDeleteData}
                            disabled={isDeleting || isUploading}
                            title="Delete my resume data"
                            className="inline-flex items-center justify-center gap-1 rounded-lg border border-[color:var(--app-border)] bg-[color:var(--app-surface)] px-2.5 py-1.5 text-xs font-medium text-[color:var(--app-danger)] transition hover:border-[color:var(--app-danger)]/40 hover:bg-[color:var(--app-danger-soft)] disabled:opacity-45"
                        >
                            <FiTrash2 className="text-[13px]" />
                            <span>{isDeleting ? "…" : "Delete"}</span>
                        </button>
                    ) : null}
                </div>
            </div>

            {/* Job Description Match */}
            <div className="rounded-xl border border-[color:var(--app-border)] bg-[color:var(--app-bg)]/50 p-3">
                <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-semibold text-[color:var(--app-text)]">
                        Job description match
                    </span>
                    {jdText.trim() ? (
                        <button
                            type="button"
                            onClick={() => onJdTextChange("")}
                            className="text-[11.5px] font-medium text-[color:var(--app-muted-2)] transition hover:text-[color:var(--app-text)]"
                        >
                            Clear
                        </button>
                    ) : null}
                </div>

                <textarea
                    value={jdText}
                    onChange={(event) => onJdTextChange(event.target.value)}
                    placeholder="Paste a job description to check skill overlap and get tailored tips…"
                    rows={4}
                    disabled={isAnalyzingJD}
                    className="rl-scroll mt-2 w-full resize-none rounded-lg border border-[color:var(--app-border)] bg-[color:var(--app-surface)] px-3 py-2 text-[13px] leading-relaxed text-[color:var(--app-text)] outline-none transition placeholder:text-[color:var(--app-muted-2)] focus:border-[color:var(--app-accent)] disabled:opacity-60"
                />

                <button
                    type="button"
                    onClick={onAnalyzeJD}
                    disabled={isAnalyzingJD || !jdText.trim() || !isIndexed}
                    className="mt-2.5 flex w-full items-center justify-center gap-1.5 rounded-lg bg-[color:var(--app-accent)] px-3 py-2 text-[13px] font-medium text-[color:var(--app-accent-fg)] transition hover:bg-[color:var(--app-accent-hover)] disabled:cursor-not-allowed disabled:opacity-45"
                >
                    <FiTarget className="text-[14px]" />
                    <span>{isAnalyzingJD ? "Analyzing fit…" : "Check Match"}</span>
                </button>
            </div>

            {/* Privacy note */}
            <div className="mt-auto flex items-start gap-2 rounded-xl border border-[color:var(--app-border)] bg-[color:var(--app-bg)]/40 px-3 py-2.5 text-[11.5px] leading-relaxed text-[color:var(--app-muted)]">
                <FiShield className="mt-0.5 shrink-0 text-[13px] text-[color:var(--app-muted-2)]" />
                <span>
                    Private to your browser session. Data auto-expires after 24 hours (or click Delete anytime). Uses Groq/HF to generate feedback.
                </span>
            </div>

            {errorMessage ? (
                <div className="flex items-start justify-between gap-2 rounded-xl border border-[color:var(--app-danger)]/35 bg-[color:var(--app-danger-soft)] px-3 py-2.5 text-xs text-[color:var(--app-danger)]">
                    <span className="leading-relaxed">{errorMessage}</span>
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
