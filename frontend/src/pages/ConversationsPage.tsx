import React, { useState } from 'react';
import type { Conversation } from '../types';
import { MessageSquare, AlertTriangle, UserCheck, Send, Phone, Bot } from 'lucide-react';

interface Props {
  conversations: Conversation[];
  onTakeOverChat?: (phone: string) => void;
}

export const ConversationsPage: React.FC<Props> = ({ conversations, onTakeOverChat }) => {
  const [selectedPhone, setSelectedPhone] = useState<string | null>(
    conversations.length > 0 ? conversations[0].customer_phone : null
  );
  const [replyText, setReplyText] = useState('');

  const selectedConv = conversations.find(c => c.customer_phone === selectedPhone);

  const handleSendReply = (e: React.FormEvent) => {
    e.preventDefault();
    if (!replyText.trim() || !selectedPhone) return;
    // In production, this posts to backend `/api/v1/webhook/human_reply`
    alert(`Human agent message sent to ${selectedPhone}: "${replyText}"`);
    setReplyText('');
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-white tracking-tight flex items-center gap-2">
          <MessageSquare className="w-6 h-6 text-orange-400" />
          <span>WhatsApp Chat Monitor & Intervention</span>
        </h1>
        <p className="text-slate-400 text-xs mt-1">
          Monitor AI agent conversations in real time and intervene whenever human support is needed
        </p>
      </div>

      {/* Two column chat interface */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-5 h-[650px] glass-panel rounded-2xl overflow-hidden border border-slate-800">
        {/* Left Column: Chat List */}
        <div className="border-r border-slate-800/80 overflow-y-auto divide-y divide-slate-800/60">
          <div className="p-3 bg-slate-900/60 text-xs font-semibold text-slate-400 uppercase tracking-wider sticky top-0 backdrop-blur-md">
            Active Chats ({conversations.length})
          </div>

          {conversations.length === 0 ? (
            <div className="p-6 text-center text-xs text-slate-500">
              No WhatsApp chats recorded yet.
            </div>
          ) : (
            conversations.map(conv => {
              const isSelected = conv.customer_phone === selectedPhone;
              const isEscalated = conv.status === 'escalated';
              const lastMsg = conv.messages && conv.messages.length > 0
                ? conv.messages[conv.messages.length - 1].content
                : 'No messages yet';

              return (
                <div
                  key={conv.id}
                  onClick={() => setSelectedPhone(conv.customer_phone)}
                  className={`p-4 cursor-pointer transition-all ${
                    isSelected
                      ? 'bg-orange-500/15 border-l-4 border-orange-500'
                      : 'hover:bg-slate-900/50'
                  }`}
                >
                  <div className="flex justify-between items-start mb-1">
                    <span className="font-semibold text-sm text-white truncate">
                      {conv.customer_name || conv.customer_phone}
                    </span>
                    {isEscalated && (
                      <span className="bg-rose-500/20 text-rose-400 text-[10px] font-bold px-1.5 py-0.5 rounded-full flex items-center gap-1 border border-rose-500/30">
                        <AlertTriangle className="w-3 h-3" /> Escalated
                      </span>
                    )}
                  </div>

                  <p className="text-xs text-slate-400 truncate">{lastMsg}</p>

                  <div className="flex items-center justify-between mt-2 text-[10px] text-slate-500">
                    <span>Lang: {conv.language.toUpperCase()}</span>
                    <span>{conv.status}</span>
                  </div>
                </div>
              );
            })
          )}
        </div>

        {/* Right Column: Chat Viewer */}
        <div className="md:col-span-2 flex flex-col justify-between bg-slate-950/40">
          {selectedConv ? (
            <>
              {/* Chat Header */}
              <div className="p-4 border-b border-slate-800 bg-slate-900/80 flex items-center justify-between">
                <div className="flex items-center space-x-3">
                  <div className="w-10 h-10 rounded-full bg-slate-800 border border-slate-700 flex items-center justify-center text-orange-400 font-bold text-sm">
                    {selectedConv.customer_name ? selectedConv.customer_name[0] : 'W'}
                  </div>
                  <div>
                    <h3 className="font-bold text-sm text-white">
                      {selectedConv.customer_name || 'WhatsApp Contact'}
                    </h3>
                    <p className="text-xs text-slate-400 flex items-center gap-1">
                      <Phone className="w-3 h-3 text-slate-500" /> {selectedConv.customer_phone}
                    </p>
                  </div>
                </div>

                {selectedConv.status === 'escalated' && (
                  <button
                    onClick={() => onTakeOverChat && onTakeOverChat(selectedConv.customer_phone)}
                    className="bg-emerald-500 hover:bg-emerald-600 text-white text-xs font-semibold px-3 py-1.5 rounded-lg flex items-center space-x-1.5 shadow-md shadow-emerald-500/20"
                  >
                    <UserCheck className="w-3.5 h-3.5" />
                    <span>Resolve & Resume Bot</span>
                  </button>
                )}
              </div>

              {/* Messages Feed */}
              <div className="p-4 flex-1 overflow-y-auto space-y-3">
                {selectedConv.messages && selectedConv.messages.length > 0 ? (
                  selectedConv.messages.map((msg, idx) => {
                    const isUser = msg.role === 'user';
                    return (
                      <div
                        key={idx}
                        className={`flex flex-col ${isUser ? 'items-start' : 'items-end'}`}
                      >
                        <div
                          className={`max-w-[80%] rounded-2xl px-4 py-2.5 text-xs sm:text-sm shadow-md ${
                            isUser
                              ? 'bg-slate-800 text-slate-200 rounded-tl-none border border-slate-700'
                              : 'bg-gradient-to-r from-orange-500 to-amber-600 text-white rounded-tr-none'
                          }`}
                        >
                          <div className="flex items-center justify-between space-x-2 text-[10px] opacity-75 mb-1">
                            <span className="font-bold flex items-center gap-1">
                              {!isUser && <Bot className="w-3 h-3" />}
                              {isUser ? 'Customer' : 'AI Assistant'}
                            </span>
                          </div>
                          <p className="whitespace-pre-wrap leading-relaxed">{msg.content}</p>
                        </div>
                      </div>
                    );
                  })
                ) : (
                  <div className="text-center py-12 text-slate-500 text-xs">
                    No messages recorded in this conversation feed yet.
                  </div>
                )}
              </div>

              {/* Input Form for Human Agent */}
              <form onSubmit={handleSendReply} className="p-3 border-t border-slate-800 bg-slate-900/60 flex items-center space-x-2">
                <input
                  type="text"
                  placeholder="Type a human response to send via WhatsApp..."
                  value={replyText}
                  onChange={e => setReplyText(e.target.value)}
                  className="flex-1 bg-slate-950 border border-slate-800 rounded-xl px-4 py-2.5 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-orange-500"
                />
                <button
                  type="submit"
                  className="bg-orange-500 hover:bg-orange-600 text-white p-2.5 rounded-xl shadow-lg shadow-orange-500/20 transition"
                >
                  <Send className="w-4 h-4" />
                </button>
              </form>
            </>
          ) : (
            <div className="flex items-center justify-center h-full text-slate-500 text-sm">
              Select a conversation to view chat logs.
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
