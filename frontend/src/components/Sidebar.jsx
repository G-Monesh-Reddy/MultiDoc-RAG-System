import React, { useCallback } from 'react';
import { UploadCloud, FileText, CheckCircle } from 'lucide-react';

const Sidebar = ({ files, setFiles, isUploading, uploadProgress, onUpload }) => {
    
    const handleFileChange = (e) => {
        if (e.target.files && e.target.files.length > 0) {
            onUpload(e.target.files);
        }
    };

    return (
        <div className="w-80 bg-white border-r border-slate-200 h-full flex flex-col p-4 shadow-sm">
            <h1 className="text-xl font-bold text-slate-800 mb-6 flex items-center gap-2">
                <FileText className="text-blue-500" />
                ChatPDF <span className="text-blue-500">Pro</span>
            </h1>

            <div className="flex-1 overflow-y-auto">
                <div className="mb-4">
                    <h2 className="text-sm font-semibold text-slate-500 uppercase tracking-wider mb-3">Upload Documents</h2>
                    
                    <label className="border-2 border-dashed border-slate-300 rounded-xl p-6 flex flex-col items-center justify-center cursor-pointer hover:bg-slate-50 hover:border-blue-400 transition-all">
                        <UploadCloud className="w-10 h-10 text-slate-400 mb-2" />
                        <span className="text-sm font-medium text-slate-600">Click to upload PDFs</span>
                        <span className="text-xs text-slate-400 mt-1">Multi-file supported</span>
                        <input 
                            type="file" 
                            multiple 
                            accept=".pdf" 
                            className="hidden" 
                            onChange={handleFileChange}
                            disabled={isUploading}
                        />
                    </label>

                    {isUploading && (
                        <div className="mt-4">
                            <div className="flex justify-between text-xs mb-1">
                                <span className="text-slate-500">Uploading & processing...</span>
                                <span className="font-medium">{uploadProgress}%</span>
                            </div>
                            <div className="w-full bg-slate-200 rounded-full h-2">
                                <div className="bg-blue-500 h-2 rounded-full transition-all duration-300" style={{ width: `${uploadProgress}%` }}></div>
                            </div>
                        </div>
                    )}
                </div>

                {files.length > 0 && (
                    <div className="mt-8">
                        <h2 className="text-sm font-semibold text-slate-500 uppercase tracking-wider mb-3">Processed Files</h2>
                        <ul className="space-y-2">
                            {files.map((f, i) => (
                                <li key={i} className="flex items-center gap-2 text-sm text-slate-700 bg-slate-50 p-2 rounded-lg border border-slate-100">
                                    <CheckCircle className="w-4 h-4 text-emerald-500 flex-shrink-0" />
                                    <span className="truncate">{f.name}</span>
                                </li>
                            ))}
                        </ul>
                    </div>
                )}
            </div>
            
            <div className="pt-4 border-t border-slate-200 mt-auto text-xs text-slate-400 text-center">
                Advanced RAG Architecture
            </div>
        </div>
    );
};

export default Sidebar;
