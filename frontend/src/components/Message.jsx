import React from 'react';
import ReactMarkdown from 'react-markdown';
import { User, Bot, FileText } from 'lucide-react';

const Message = ({ message }) => {
    const isUser = message.role === 'user';

    return (
        <div className={`flex gap-4 p-6 ${isUser ? 'bg-white' : 'bg-slate-50'}`}>
            <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 mt-1 ${isUser ? 'bg-blue-100 text-blue-600' : 'bg-indigo-100 text-indigo-600'}`}>
                {isUser ? <User size={18} /> : <Bot size={18} />}
            </div>
            
            <div className="flex-1 max-w-4xl">
                <div className="prose prose-slate max-w-none text-slate-800">
                    {message.content ? (
                        <ReactMarkdown>{message.content}</ReactMarkdown>
                    ) : (
                        <span className="flex items-center gap-1 text-slate-400">
                            <span className="animate-pulse">●</span>
                            <span className="animate-pulse animation-delay-200">●</span>
                            <span className="animate-pulse animation-delay-400">●</span>
                        </span>
                    )}
                </div>
                
                {message.sources && message.sources.length > 0 && (
                    <div className="mt-4 pt-3 border-t border-slate-200">
                        <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-2">Sources used:</p>
                        <div className="flex flex-wrap gap-2">
                            {message.sources.map((src, idx) => (
                                <div key={idx} className="flex items-center gap-1.5 bg-white border border-slate-200 text-slate-600 text-xs px-2.5 py-1.5 rounded-md shadow-sm">
                                    <FileText size={12} className="text-indigo-400" />
                                    <span className="font-medium">{src.source}</span>
                                    <span className="text-slate-400">|</span>
                                    <span>Page {src.page}</span>
                                </div>
                            ))}
                        </div>
                    </div>
                )}
            </div>
        </div>
    );
};

export default Message;
