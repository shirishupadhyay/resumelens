import { FiFileText, FiMoon, FiSun, FiUpload } from "react-icons/fi";

export default function Navbar({
    isDarkTheme,
    onThemeToggle,
    onUploadClick,
    indexedFilename,
    isUploading,
}) {
    return (
        <header className="relative z-10 shrink-0 border-b border-[color:var(--app-border)] bg-[color:var(--app-surface)]">
            <div className="mx-auto flex h-14 w-full max-w-[1240px] items-center justify-between gap-3 px-4 sm:px-6">
                <div className="flex min-w-0 items-center gap-2.5">
                    <div className="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-[color:var(--app-accent)] text-[color:var(--app-accent-fg)]">
                        <FiFileText className="text-[16px]" />
                    </div>
                    <span className="font-display text-[1.22rem] font-medium tracking-tight text-[color:var(--app-text)]">
                        Resume Lens
                    </span>
                </div>

                <div className="flex items-center gap-2">
                    {indexedFilename ? (
                        <div className="hidden max-w-[220px] items-center gap-1.5 rounded-full border border-[color:var(--app-border)] bg-[color:var(--app-surface-2)] px-3 py-1 text-xs text-[color:var(--app-text)] md:flex">
                            <span className="h-1.5 w-1.5 shrink-0 rounded-full bg-[color:var(--app-success)]" />
                            <span className="truncate font-medium">{indexedFilename}</span>
                        </div>
                    ) : null}

                    <button
                        type="button"
                        onClick={onThemeToggle}
                        aria-pressed={isDarkTheme}
                        aria-label={isDarkTheme ? "Switch to light mode" : "Switch to dark mode"}
                        title={isDarkTheme ? "Switch to light mode" : "Switch to dark mode"}
                        className="inline-flex h-8.5 w-8.5 items-center justify-center rounded-lg border border-[color:var(--app-border)] bg-transparent text-[color:var(--app-muted)] transition hover:bg-[color:var(--app-surface-2)] hover:text-[color:var(--app-text)]"
                    >
                        {isDarkTheme ? (
                            <FiSun className="text-[15px]" />
                        ) : (
                            <FiMoon className="text-[15px]" />
                        )}
                    </button>

                    <button
                        type="button"
                        onClick={onUploadClick}
                        disabled={isUploading}
                        className="inline-flex h-8.5 items-center gap-1.5 rounded-lg bg-[color:var(--app-accent)] px-3.5 text-[13px] font-medium text-[color:var(--app-accent-fg)] transition hover:bg-[color:var(--app-accent-hover)] disabled:opacity-50"
                    >
                        <FiUpload className="text-[13.5px]" />
                        <span>{isUploading ? "Uploading…" : indexedFilename ? "Replace PDF" : "Upload Resume"}</span>
                    </button>
                </div>
            </div>
        </header>
    );
}
