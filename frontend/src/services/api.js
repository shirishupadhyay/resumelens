import axios from "axios";

// In dev (npm run dev), Vite proxies /api to localhost:8000 (see vite.config.js).
// In production (Docker), nginx proxies /api to the backend container.
// Either way, the frontend never needs to know the backend's actual host.
const api = axios.create({
	baseURL: import.meta.env.VITE_API_BASE_URL || "/api",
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

export async function sendCareerQuestion(question) {
	const { data } = await api.post("/chat", { question });
	return data;
}
