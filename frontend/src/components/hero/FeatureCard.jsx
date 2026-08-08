export default function FeatureCard({ icon, title, description, accent = "from-violet-500 to-fuchsia-500", isActive = false, onClick }) {
    const Icon = icon;

    return (
        <button
            type="button"
            onClick={onClick}
            className={`group rounded-[26px] border p-5 text-left backdrop-blur-2xl transition duration-300 hover:-translate-y-1 ${
                isActive ? "border-fuchsia-400/40 bg-white/[0.1] shadow-[0_20px_50px_rgba(124,58,237,0.16)]" : "border-white/10 bg-white/[0.05] hover:border-white/20 hover:bg-white/[0.08]"
            }`}
        >
            <div className={`mb-4 grid h-12 w-12 place-items-center rounded-2xl bg-gradient-to-br ${accent} text-xl text-white shadow-[0_15px_35px_rgba(124,58,237,0.28)]`}>
                <Icon />
            </div>

            <h3 className="text-[1.02rem] font-semibold text-white">{title}</h3>
            <p className="mt-2 text-sm leading-6 text-white/55">{description}</p>
        </button>
    );
}
