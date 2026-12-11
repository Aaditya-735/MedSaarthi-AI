import axios from "axios";
import { getSessionId } from "./session";

const API = axios.create({
    baseURL:
        import.meta.env.VITE_API_URL ||
        "https://medsaarthi-ai-backend.onrender.com",
});

export const analyzeReport = async (file) => {

    const formData = new FormData();

    formData.append("session_id", getSessionId());
    formData.append("file", file);

    const response = await API.post(
        "/report/analyze",
        formData,
        {
            headers: {
                "Content-Type": "multipart/form-data",
            },
        }
    );

    return response.data;
};



export const sendChatMessage = async (message) => {
    const response = await API.post("/chat", {
        session_id: getSessionId(),
        message: message,
    });

    return response.data;
};

export const searchMedical = async (query) => {

    const response = await API.post(
        "/search",
        {
            query: query
        }
    );

    return response.data;
};

export const checkEmergency = async (symptoms) => {

    const response = await API.post(
        "/emergency",
        {
            symptoms: symptoms
        }
    );

    return response.data;
};