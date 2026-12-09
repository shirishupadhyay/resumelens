import FeatureCard from "./FeatureCard";

import { FiPaperclip, FiSend, FiStar } from "react-icons/fi";

export default function Hero({
    activeDocument,
    activeChat,
    activeFeature,
    activeFeatureId,
    featureCards,
    draftMessage,
    onDraftChange,
    onSendMessage,
    onSelectFeature,
}) {
    return (
        <main className="flex flex-1 items-stretch justify-center">
            <section className="flex w-full max-w-[1120px] flex-col justify-between rounded-[32px] border border-white/10 bg-white/[0.03] px-4 py-8 shadow-[0_25px_100px_rgba(0,0,0,0.28)] backdrop-blur-2xl sm:px-6 lg:px-10 lg:py-10">
                <div className="flex flex-1 flex-col items-center justify-center text-center">
                    <div className="mb-7 grid h-14 w-14 place-items-center rounded-[22px] border border-fuchsia-400/20 bg-white/[0.05] text-3xl text-fuchsia-300 shadow-[0_0_50px_rgba(217,70,239,0.15)]">
                        <FiStar />
                    </div>

                    <h1 className="max-w-3xl text-4xl font-bold tracking-tight text-white sm:text-5xl lg:text-6xl">
                        Welcome to <span className="bg-[linear-gradient(90deg,#f8fafc,#c084fc,#22d3ee)] bg-clip-text text-transparent">Resume Lens</span>
                    </h1>

                    <p className="mt-5 max-w-2xl text-base leading-7 text-white/58 sm:text-lg">
                        {activeFeature?.description ?? "Your AI career assistant that helps you understand your resume and achieve your career goals."}
                    </p>

                    <div className="mt-4 flex flex-wrap items-center justify-center gap-3 text-xs text-white/45">
                        <span className="rounded-full border border-white/10 bg-white/5 px-3 py-1">Active file: {activeDocument?.name ?? "Resume.pdf"}</span>
                        <span className="rounded-full border border-white/10 bg-white/5 px-3 py-1">Conversation: {activeChat?.title ?? "My projects"}</span>
                    </div>

                    <div className="mt-10 grid w-full gap-4 md:grid-cols-2 xl:grid-cols-4">
                        {featureCards.map((feature) => (
                            <FeatureCard
                                key={feature.id}
                                {...feature}
                                isActive={feature.id === activeFeatureId}
                                onClick={() => onSelectFeature(feature.id)}
                            />
                        ))}
                    </div>
                </div>

                <div className="mx-auto w-full max-w-4xl pt-10 sm:pt-12">
                    <div className="flex items-center gap-3 rounded-[24px] border border-fuchsia-500/60 bg-[#0d1120]/90 px-4 py-3 shadow-[0_0_0_1px_rgba(168,85,247,0.08),0_20px_45px_rgba(124,58,237,0.25)] backdrop-blur-2xl sm:pl-5 sm:pr-3">
                        <button className="grid h-10 w-10 shrink-0 place-items-center rounded-2xl text-lg text-white/70 transition hover:bg-white/10 hover:text-white">
                            <FiPaperclip />
                        </button>

                        <input
                            type="text"
                            value={draftMessage}
                            onChange={(event) => onDraftChange(event.target.value)}
                            placeholder={`Ask about ${activeDocument?.name ?? "your resume"}...`}
                            className="min-w-0 flex-1 bg-transparent text-sm text-white outline-none placeholder:text-white/35 sm:text-[1rem]"
                        />

                        <button
                            type="button"
                            onClick={onSendMessage}
                            className="grid h-12 w-12 shrink-0 place-items-center rounded-2xl bg-[linear-gradient(135deg,#a855f7,#7c3aed)] text-white shadow-[0_16px_35px_rgba(124,58,237,0.35)] transition hover:-translate-y-0.5 hover:shadow-[0_20px_40px_rgba(124,58,237,0.45)]"
                        >
                            <FiSend className="translate-x-[1px]" />
                        </button>
                    </div>

                    <div className="mt-4 flex items-center justify-center gap-2 text-xs text-white/42 sm:text-sm">
                        <span className="text-base text-white/55">🔒</span>
                        <span>Focused on {activeFeature?.title ?? "Ask Anything"}. Your data is private and secure.</span>
                    </div>
                </div>
            </section>
        </main>
    );
}
