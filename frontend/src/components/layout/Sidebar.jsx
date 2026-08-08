export default function Sidebar({ documents, activeDocumentId, activeChatId, chats, onSelectDocument, onSelectChat }) {
    return (
        <aside className="w-full shrink-0 lg:w-[340px]">
            <div className="flex h-full flex-col rounded-[28px] border border-white/10 bg-white/[0.045] p-3 shadow-[0_20px_80px_rgba(0,0,0,0.35)] backdrop-blur-2xl sm:p-4">
                <div className="mb-5 flex items-center justify-between px-1">
                    <div className="flex items-center gap-2 text-white/90">
                        <span className="text-lg">▣</span>
                        <h2 className="text-lg font-semibold">Documents</h2>
                    </div>

                    <button className="grid h-9 w-9 place-items-center rounded-2xl border border-white/10 bg-white/5 text-xl text-white/65 transition hover:-translate-y-0.5 hover:bg-white/10">
                        +
                    </button>
                </div>

                <div className="space-y-3">
                    {documents.map((document) => {
                        const isActive = document.id === activeDocumentId;
                        const DocumentIcon = document.icon;

                        return (
                            <button
                                type="button"
                                key={document.name}
                                onClick={() => onSelectDocument(document.id)}
                                className={`group w-full rounded-[26px] border p-4 text-left transition duration-300 hover:-translate-y-0.5 ${
                                    isActive
                                        ? "border-fuchsia-400/40 bg-white/[0.09] shadow-[0_18px_50px_rgba(124,58,237,0.16)]"
                                        : "border-white/10 bg-white/[0.05] hover:border-white/15 hover:bg-white/[0.08]"
                                }`}
                            >
                            <div className="flex items-start gap-3">
                                <div className={`grid h-11 w-11 place-items-center rounded-2xl border ${isActive ? "border-fuchsia-300/30 bg-fuchsia-500/20" : "border-white/10 bg-black/15"} text-lg text-white`}>
                                    <DocumentIcon className="text-lg" />
                                </div>

                                <div className="min-w-0 flex-1">
                                    <div className="flex items-start justify-between gap-3">
                                        <div>
                                            <h3 className="truncate font-medium text-white">{document.name}</h3>
                                            <p className="mt-1 text-sm text-white/45">{document.meta}</p>
                                        </div>

                                        <span className={`mt-2 h-2.5 w-2.5 rounded-full ${isActive ? "bg-fuchsia-300" : "bg-emerald-400"} shadow-[0_0_10px_rgba(52,211,153,0.7)]`} />
                                    </div>
                                    <p className="mt-3 text-xs uppercase tracking-[0.28em] text-white/30">{document.status}</p>
                                </div>

                                <span className="text-xl leading-none text-white/35 opacity-0 transition group-hover:opacity-100">⋮</span>
                            </div>
                            </button>
                        );
                    })}
                </div>

                <div className="mt-6 flex flex-1 flex-col">
                    <div className="mb-4 flex items-center gap-2 px-1 text-white/90">
                        <span className="text-lg">◌</span>
                        <h2 className="text-lg font-semibold">Recent Chats</h2>
                    </div>

                    <div className="space-y-2 rounded-[24px] border border-white/10 bg-black/15 p-2 backdrop-blur-xl">
                        {chats.map((chat) => {
                            const isActive = chat.id === activeChatId;

                            return (
                                <button
                                    key={chat.id}
                                    type="button"
                                    onClick={() => onSelectChat(chat.id)}
                                    className={`flex w-full items-center justify-between rounded-2xl px-4 py-3 text-left transition duration-300 ${
                                        isActive ? "bg-white/10 text-white shadow-[0_10px_30px_rgba(0,0,0,0.2)]" : "text-white/68 hover:bg-white/[0.05] hover:text-white"
                                    }`}
                                >
                                    <span className="text-sm font-medium">{chat.title}</span>
                                    <span className="text-xs text-white/38">{chat.time}</span>
                                </button>
                            );
                        })}
                    </div>
                </div>

                <div className="mt-6 rounded-[26px] border border-violet-400/20 bg-[linear-gradient(180deg,rgba(124,58,237,0.92),rgba(67,56,202,0.75))] p-5 shadow-[0_20px_60px_rgba(124,58,237,0.25)] transition duration-300 hover:-translate-y-0.5">
                    <div className="mb-4 flex h-11 w-11 items-center justify-center rounded-2xl bg-white/12 text-2xl">
                        ✦
                    </div>
                    <h3 className="text-lg font-semibold">Unlock More with Pro</h3>
                    <p className="mt-2 max-w-[220px] text-sm leading-6 text-white/70">
                        Get advanced insights, longer answers, and more.
                    </p>
                    <button className="mt-5 rounded-2xl bg-white px-5 py-3 text-sm font-semibold text-violet-700 transition hover:bg-violet-50">
                        Upgrade to Pro
                    </button>
                </div>

                <button className="mt-4 flex items-center gap-2 px-1 text-sm text-white/55 transition hover:text-white/85">
                    <span>‹</span>
                    <span>Collapse</span>
                </button>
            </div>
        </aside>
    );

}
