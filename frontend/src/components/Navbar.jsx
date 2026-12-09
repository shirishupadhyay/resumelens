import { FiUploadCloud } from "react-icons/fi";

export default function Navbar() {

    return (

        <nav className="h-[72px] border-b border-white/10 backdrop-blur-xl bg-white/5">

            <div className="mx-auto flex h-full max-w-[1600px] items-center justify-between px-8">

                <h1 className="text-3xl font-bold">

                    Resume Lens

                </h1>

                <button className="flex items-center gap-2 rounded-xl bg-gradient-to-r from-blue-600 to-purple-600 px-5 py-3 transition hover:scale-105">

                    <FiUploadCloud />

                    Upload Resume

                </button>

            </div>

        </nav>

    );

}
