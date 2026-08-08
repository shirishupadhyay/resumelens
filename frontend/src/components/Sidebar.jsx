import {

    FiFileText,

    FiClock,

    FiSettings

} from "react-icons/fi";

export default function Sidebar() {

    return (

        <aside className="m-6 w-[300px] rounded-3xl border border-white/10 bg-white/5 p-6 backdrop-blur-xl">

            <h2 className="mb-8 text-xl font-semibold">

                Documents

            </h2>

            <div className="space-y-4">

                <div className="rounded-xl bg-white/5 p-4 hover:bg-white/10">

                    <FiFileText className="mb-2 text-2xl" />

                    Resume.pdf

                </div>

                <div className="rounded-xl bg-white/5 p-4 hover:bg-white/10">

                    <FiClock className="mb-2 text-2xl" />

                    Recent Chats

                </div>

            </div>

            <div className="mt-auto pt-12">

                <button className="flex w-full items-center gap-2 rounded-xl border border-white/10 bg-white/5 p-4 hover:bg-white/10">

                    <FiSettings />

                    Settings

                </button>

            </div>

        </aside>

    );

}
