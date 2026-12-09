import axios from "axios";

function resolveApiBaseUrl() {
    const raw = (
        import.meta.env.VITE_API_URL ||
        import.meta.env.VITE_API_BASE_URL ||
        "/api"
    ).trim();

    if (!raw || raw === "/api") return "/api";

    const withoutTrailingSlash = raw.replace(/\/+$/, "");
    if (withoutTrailingSlash.endsWith("/api")) {
        return withoutTrailingSlash;
    }
    return `${withoutTrailingSlash}/api`;
}

const api = axios.create({
    baseURL: resolveApiBaseUrl(),
});

export async function uploadResume(file) {
    const formData = new FormData();
    formData.append("file", file);
    const { data } = await api.post("/upload", formData, {
        headers: {
            "Content-Type": "multipart/form-data",
        },
    });
    return data;
}

export async function sendCareerQuestion(question, docId = null, filename = null) {
    const payload = { question };
    if (docId) payload.doc_id = docId;
    if (filename) payload.filename = filename;
    const { data } = await api.post("/chat", payload);
    return data;
}

export async function analyzeJD(filename, jdText, docId = null) {
    const payload = {
        filename,
        jd_text: jdText,
    };
    if (docId) payload.doc_id = docId;
    const { data } = await api.post("/jd/analyze", payload);
    return data;
}

export async function improveResume(docId = null, filename = null) {
    const payload = {};
    if (docId) payload.doc_id = docId;
    if (filename) payload.filename = filename;
    const { data } = await api.post("/improve", payload);
    return data;
}
