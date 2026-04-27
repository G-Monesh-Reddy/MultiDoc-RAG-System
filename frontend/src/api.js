import axios from "axios";

const API_URL = "https://multidoc-rag-system.onrender.com";

export const uploadFiles = async (files, onProgress) => {
    const formData = new FormData();
    for (let i = 0; i < files.length; i++) {
        formData.append("files", files[i]);
    }

    const response = await axios.post(`${API_URL}/upload`, formData, {
        headers: {
            "Content-Type": "multipart/form-data",
        },
        onUploadProgress: (progressEvent) => {
            const percentCompleted = Math.round(
                (progressEvent.loaded * 100) / progressEvent.total,
            );
            if (onProgress) onProgress(percentCompleted);
        },
    });

    return response.data;
};

export const streamChat = async (
    query,
    history,
    onChunk,
    onSources,
    onError,
    onDone,
) => {
    try {
        const response = await fetch(`${API_URL}/chat`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({ query, history }),
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const reader = response.body.getReader();
        console.log(reader);
        console.log(response);
        const decoder = new TextDecoder("utf-8");

        while (true) {
            const { value, done } = await reader.read();
            if (done) {
                if (onDone) onDone();
                break;
            }

            const chunk = decoder.decode(value, { stream: true });
            const lines = chunk.split("\n");

            for (const line of lines) {
                if (line.startsWith("data: ")) {
                    const dataStr = line.replace("data: ", "").trim();
                    if (dataStr === "[DONE]") {
                        if (onDone) onDone();
                        return;
                    }
                    if (dataStr) {
                        try {
                            const data = JSON.parse(dataStr);
                            if (data.token) {
                                onChunk(data.token);
                            } else if (data.sources) {
                                onSources(data.sources);
                            }
                        } catch (e) {
                            console.error("Error parsing SSE data", e);
                        }
                    }
                }
            }
        }
    } catch (error) {
        if (onError) onError(error);
    }
};
