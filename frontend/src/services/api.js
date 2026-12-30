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

export function extractErrorMessage(err, fallback) {
    if (err?.response?.status === 429) {
        return (
            err?.response?.data?.detail ||
            "Rate limit or daily AI quota reached. Please wait a minute and try again."
        );
    }
    return err?.response?.data?.detail || fallback;
}

export async function checkHealth(signal) {
    const { data } = await api.get("/health", { signal, timeout: 45000 });
    if (!data || data.status !== "ok") {
        throw new Error("Invalid health check response.");
    }
    return data;
}

export async function getDocumentStatus(docId) {
    const { data } = await api.get(`/document/${encodeURIComponent(docId)}`);
    return data;
}

export async function deleteDocument(docId) {
    const { data } = await api.delete(`/document/${encodeURIComponent(docId)}`);
    return data;
}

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

export async function sendCareerQuestion(
    question,
    docId = null,
    filename = null,
    history = [],
) {
    const payload = { question };
    if (docId) payload.doc_id = docId;
    if (filename) payload.filename = filename;
    if (Array.isArray(history) && history.length > 0) payload.history = history;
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
