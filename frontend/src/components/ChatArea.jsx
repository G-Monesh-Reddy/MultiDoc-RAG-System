import React, { useRef, useEffect, useState } from 'react';
import { Send, Loader2 } from 'lucide-react';
import Message from './Message';
import { streamChat } from '../api';

const ChatArea = ({ filesUploaded }) => {
    const [messages, setMessages] = useState([{ role: 'assistant', content: 'Hello! Upload a PDF and ask me anything about it.', sources: [] }]);
    const [input, setInput] = useState('');
    const [isTyping, setIsTyping] = useState(false);
    const messagesEndRef = useRef(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages, isTyping]);

    const handleSubmit = async (e) => {
        e.preventDefault();
        if (!input.trim() || isTyping) return;

        const userMsg = input;
        setInput('');
        
        const newMessages = [...messages, { role: 'user', content: userMsg }];
        setMessages(newMessages);
        setIsTyping(true);
        
        // Add empty assistant message for streaming
        setMessages(prev => [...prev, { role: 'assistant', content: '', sources: [] }]);

        // Send just previous messages for history (limit to last 4)
        const history = newMessages.slice(-5, -1);

        let currentContent = '';
        
        await streamChat(
            userMsg,
            history,
            (chunkToken) => {
                currentContent += chunkToken;
                setMessages(prev => {
                    const updated = [...prev];
                    updated[updated.length - 1].content = currentContent;
                    return updated;
                });
            },
            (sources) => {
                setMessages(prev => {
                    const updated = [...prev];
                    updated[updated.length - 1].sources = sources;
                    return updated;
                });
            },
            (err) => {
                console.error("Chat error:", err);
                setIsTyping(false);
            },
            () => {
                setIsTyping(false);
            }
        );
    };

    return (
        <div className="flex-1 flex flex-col h-full bg-white relative">
            <div className="flex-1 overflow-y-auto pb-32">
                {messages.map((msg, idx) => (
                    <Message key={idx} message={msg} />
                ))}
                <div ref={messagesEndRef} />
            </div>

            <div className="absolute bottom-0 left-0 w-full bg-gradient-to-t from-white via-white to-transparent pt-10 pb-6 px-8">
                <form onSubmit={handleSubmit} className="max-w-4xl mx-auto relative flex items-end bg-white border border-slate-300 rounded-2xl shadow-sm focus-within:ring-2 focus-within:ring-blue-100 focus-within:border-blue-400 transition-all">
                    <textarea
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        onKeyDown={(e) => {
                            if (e.key === 'Enter' && !e.shiftKey) {
                                e.preventDefault();
                                handleSubmit(e);
                            }
                        }}
                        placeholder={filesUploaded ? "Ask a question about your documents..." : "Upload a document first..."}
                        className="w-full max-h-32 min-h-[56px] py-4 pl-4 pr-14 resize-none bg-transparent outline-none text-slate-700"
                        rows={1}
                    />
                    <button 
                        type="submit" 
                        disabled={!input.trim() || isTyping || !filesUploaded}
                        className="absolute right-3 bottom-3 p-2 bg-blue-500 text-white rounded-xl hover:bg-blue-600 disabled:bg-slate-200 disabled:text-slate-400 transition-colors"
                    >
                        {isTyping ? <Loader2 size={20} className="animate-spin" /> : <Send size={20} />}
                    </button>
                </form>
                <div className="text-center mt-2 text-xs text-slate-400">
                    AI can make mistakes. Verify important information.
                </div>
            </div>
        </div>
    );
};

export default ChatArea;
