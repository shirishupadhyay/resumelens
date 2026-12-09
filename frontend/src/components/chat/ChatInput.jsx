import { useEffect, useRef } from "react";
import { FiArrowUp } from "react-icons/fi";

export default function ChatInput({
    value,
    onChange,
    onSubmit,
    disabled,
    placeholder,
}) {
    const textareaRef = useRef(null);

    useEffect(() => {
        const el = textareaRef.current;
        if (!el) return;
        el.style.height = "auto";
        el.style.height = `${Math.min(el.scrollHeight, 148)}px`;
    }, [value]);

    const handleKeyDown = (event) => {
        if (event.key === "Enter" && !event.shiftKey) {
            event.preventDefault();
            onSubmit();
        }
    };

    return (
        <div className="border-t border-[color:var(--app-border)] bg-[color:var(--app-surface)] px-3.5 py-3 sm:px-4">
            <div className="flex items-end gap-2.5 rounded-xl border border-[color:var(--app-border-strong)] bg-[color:var(--app-bg)] px-3.5 py-2.5 transition focus-within:border-[color:var(--app-accent)]">
                <span className="font-claude-mono rl-cursor mb-1 shrink-0 select-none text-[13.5px] font-semibold text-[color:var(--app-accent)]">
                    &gt;
                </span>

                <textarea
                    ref={textareaRef}
                    rows={1}
                    value={value}
                    onChange={(event) => onChange(event.target.value)}
                    onKeyDown={handleKeyDown}
                    placeholder={placeholder}
                    className="font-claude-mono rl-scroll max-h-[148px] min-h-[24px] min-w-0 flex-1 resize-none bg-transparent py-0.5 text-[13.5px] leading-6 text-[color:var(--app-text)] outline-none placeholder:text-[color:var(--app-muted-2)]"
                />

                <button
                    type="button"
                    onClick={onSubmit}
                    disabled={disabled || !value.trim()}
                    aria-label="Send message"
                    className="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-[color:var(--app-accent)] text-[color:var(--app-accent-fg)] transition hover:bg-[color:var(--app-accent-hover)] disabled:cursor-not-allowed disabled:opacity-35"
                >
                    <FiArrowUp className="text-[15px]" />
                </button>
            </div>

            <div className="font-claude-mono mt-1.5 flex items-center justify-between px-1 text-[10.5px] text-[color:var(--app-muted-2)]">
                <span>Enter to send · Shift+Enter for newline</span>
                <span className="hidden sm:inline">grounded retrieval</span>
            </div>
        </div>
    );
}
