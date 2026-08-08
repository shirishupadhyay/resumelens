import { FiMoon, FiSun, FiUpload } from "react-icons/fi";

export default function Navbar({ isThemeFlipped, onThemeToggle, onUploadClick }) {
    return (
        <header className="relative z-10 border-b border-[color:var(--app-border)] bg-[color:var(--app-surface)] backdrop-blur-2xl">
            <div className="mx-auto flex h-[76px] w-full max-w-6xl items-center justify-between px-4 sm:px-6 lg:px-8">
                <div className="flex items-center gap-3">
                    <div className="grid h-10 w-10 place-items-center rounded-2xl bg-[linear-gradient(135deg,#0f766e,#14b8a6)] shadow-[0_10px_30px_rgba(15,118,110,0.24)]">
                        <span className="text-lg font-black text-white">C</span>
                    </div>

                    <div>
                        <h1 style={{ fontFamily: "var(--font-heading)" }} className="text-[1rem] font-semibold tracking-tight text-[color:var(--app-text)] sm:text-[1.1rem]">
                            CareerGPT
                        </h1>
                        <p className="text-xs text-[color:var(--app-muted)]">Resume guidance agent</p>
                    </div>
                </div>

                <div className="flex items-center gap-3 sm:gap-4">
                    <button
                        type="button"
                        onClick={onThemeToggle}
                        aria-pressed={isThemeFlipped}
                        className="inline-flex items-center gap-2 rounded-full border border-[color:var(--app-border)] bg-transparent px-3 py-2 text-sm font-medium text-[color:var(--app-text)] transition hover:bg-[color:var(--app-accent-soft)] sm:px-4"
                    >
                        {isThemeFlipped ? <FiSun className="text-base" /> : <FiMoon className="text-base" />}
                        <span className="hidden sm:inline">Theme</span>
                    </button>

                    <button
                        type="button"
                        onClick={onUploadClick}
                        className="inline-flex items-center gap-2 rounded-full bg-[color:var(--app-text)] px-4 py-2.5 text-sm font-semibold text-[color:var(--app-bg)] shadow-[0_10px_30px_rgba(0,0,0,0.12)] transition hover:-translate-y-0.5"
                    >
                        <FiUpload className="text-base" />
                        <span>Upload Resume</span>
                    </button>

                    <div className="hidden h-10 w-10 place-items-center rounded-full border border-[color:var(--app-border)] text-sm font-semibold text-[color:var(--app-muted)] sm:grid">
                        <span>AG</span>
                    </div>
                </div>
            </div>
        </header>
    );

}
