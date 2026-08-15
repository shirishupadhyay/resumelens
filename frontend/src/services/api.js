// api.js — corrected
import axios from "axios";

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

export async function analyzeJD(filename, jdText) {
	const { data } = await api.post("/jd/analyze", {
		filename,
		jd_text: jdText,
	});
	return data;
}
