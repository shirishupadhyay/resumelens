import { FiFileText, FiMoon, FiSun, FiUpload } from "react-icons/fi";

function BrandSparkIcon() {
    return (
        <svg
            viewBox="0 0 24 24"
            fill="none"
            className="h-4 w-4 text-[color:var(--app-accent-fg)]"
            aria-hidden="true"
        >
            <path
                d="M12 2.5V7.5M12 16.5V21.5M2.5 12H7.5M16.5 12H21.5M5.28 5.28L8.82 8.82M15.18 15.18L18.72 18.72M18.72 5.28L15.18 8.82M8.82 15.18L5.28 18.72"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
            />
        </svg>
    );
}

export default function Navbar({
    isThemeFlipped,
    onThemeToggle,
    onUploadClick,
    indexedFilename,
    isUploading,
}) {
    return (
        <header className="relative z-10 shrink-0 border-b border-[color:var(--app-border)] bg-[color:var(--app-surface)]/90 backdrop-blur-xl">
            <div className="mx-auto flex h-14 w-full max-w-[1280px] items-center justify-between gap-3 px-4 sm:px-6 lg:px-8">
                <div className="flex min-w-0 items-center gap-3">
                    <div className="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-[color:var(--app-accent)] shadow-sm">
                        <BrandSparkIcon />
                    </div>

                    <div className="flex min-w-0 items-baseline gap-2.5">
                        <span className="font-claude-serif text-[1.18rem] font-medium tracking-tight text-[color:var(--app-text)]">
                            Resume Lens
                        </span>
                    </div>
                </div>

                <div className="flex items-center gap-2 sm:gap-2.5">
                    {indexedFilename ? (
                        <div className="font-claude-mono hidden max-w-[210px] items-center gap-1.5 rounded-lg border border-[color:var(--app-border)] bg-[color:var(--app-surface-2)] px-2.5 py-1.5 text-[11.5px] text-[color:var(--app-text)] md:flex">
                            <span className="rl-led h-1.5 w-1.5 shrink-0 rounded-full bg-[color:var(--app-success)]" />
                            <FiFileText className="shrink-0 text-[12px] text-[color:var(--app-muted)]" />
                            <span className="truncate">{indexedFilename}</span>
                        </div>
                    ) : null}

                    <button
                        type="button"
                        onClick={onThemeToggle}
                        aria-pressed={isThemeFlipped}
                        title={isThemeFlipped ? "Switch to dark theme" : "Switch to light theme"}
                        className="font-claude-mono inline-flex h-8.5 items-center gap-1.5 rounded-lg border border-[color:var(--app-border)] bg-transparent px-2.5 text-[12px] font-medium text-[color:var(--app-muted)] transition hover:border-[color:var(--app-border-strong)] hover:bg-[color:var(--app-surface-2)] hover:text-[color:var(--app-text)]"
                    >
                        {isThemeFlipped ? (
                            <FiMoon className="text-[13.5px]" />
                        ) : (
                            <FiSun className="text-[13.5px]" />
                        )}
                        <span className="hidden sm:inline">{isThemeFlipped ? "Dark" : "Light"}</span>
                    </button>

                    <button
                        type="button"
                        onClick={onUploadClick}
                        disabled={isUploading}
                        className="font-claude-sans inline-flex h-8.5 items-center gap-1.5 rounded-lg bg-[color:var(--app-accent)] px-3 text-[12.5px] font-medium text-[color:var(--app-accent-fg)] transition hover:bg-[color:var(--app-accent-hover)] disabled:opacity-50"
                    >
                        <FiUpload className="text-[13px]" />
                        <span>{isUploading ? "Indexing…" : indexedFilename ? "Replace PDF" : "Upload PDF"}</span>
                    </button>
                </div>
            </div>
        </header>
    );
}
