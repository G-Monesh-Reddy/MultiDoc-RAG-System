import React, { useState } from 'react';
import Sidebar from './components/Sidebar';
import ChatArea from './components/ChatArea';
import { uploadFiles } from './api';

function App() {
    const [files, setFiles] = useState([]);
    const [isUploading, setIsUploading] = useState(false);
    const [uploadProgress, setUploadProgress] = useState(0);

    const handleUpload = async (uploadedFiles) => {
        setIsUploading(true);
        setUploadProgress(0);

        try {
            await uploadFiles(uploadedFiles, (progress) => {
                setUploadProgress(progress);
            });
            
            // Assuming successful upload
            const newFiles = Array.from(uploadedFiles).map(f => ({ name: f.name }));
            setFiles(prev => [...prev, ...newFiles]);
            
        } catch (error) {
            console.error("Upload failed", error);
            alert("Failed to upload files. Make sure backend is running.");
        } finally {
            setIsUploading(false);
            setUploadProgress(0);
        }
    };

    return (
        <div className="flex h-screen bg-slate-50 font-sans">
            <Sidebar 
                files={files} 
                setFiles={setFiles} 
                isUploading={isUploading}
                uploadProgress={uploadProgress}
                onUpload={handleUpload}
            />
            <ChatArea filesUploaded={files.length > 0} />
        </div>
    );
}

export default App;
