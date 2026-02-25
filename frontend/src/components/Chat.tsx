import React, { useState, useRef, useEffect } from 'react';
import { Send, Loader2, CheckCircle, XCircle, ShieldAlert } from 'lucide-react';
import { APP_CONFIG } from '../config/appConfig';
import ReactMarkdown from 'react-markdown';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  tools_used?: string[];
  hitl_pending?: boolean;
  approval_id?: string;
  approval_tool?: string;
  approval_args?: string;
  hitl_resolved?: 'approved' | 'rejected';
}

// ─── HITL Approval Card ───────────────────────────────────────────────────────

function HitlCard({
  msg,
  onApprove,
  onReject,
}: {
  msg: Message;
  onApprove: (msgId: string) => void;
  onReject: (msgId: string) => void;
}) {
  let argsDisplay = '(no arguments)';
  if (msg.approval_args) {
    try {
      argsDisplay = JSON.stringify(JSON.parse(msg.approval_args), null, 2);
    } catch {
      argsDisplay = msg.approval_args;
    }
  }

  if (msg.hitl_resolved === 'approved') {
    return (
      <div className="mt-3 rounded-lg border border-green-200 dark:border-green-800 bg-green-50 dark:bg-green-900/20 p-3 flex items-center gap-2 text-sm text-green-700 dark:text-green-300">
        <CheckCircle className="w-4 h-4 flex-shrink-0" />
        Action approved — re-executing…
      </div>
    );
  }

  if (msg.hitl_resolved === 'rejected') {
    return (
      <div className="mt-3 rounded-lg border border-red-200 dark:border-red-800 bg-red-50 dark:bg-red-900/20 p-3 flex items-center gap-2 text-sm text-red-700 dark:text-red-300">
        <XCircle className="w-4 h-4 flex-shrink-0" />
        Action rejected.
      </div>
    );
  }

  return (
    <div className="mt-3 rounded-xl border border-yellow-300 dark:border-yellow-700 bg-yellow-50 dark:bg-yellow-900/20 p-4">
      <div className="flex items-center gap-2 mb-3">
        <ShieldAlert className="w-5 h-5 text-yellow-600 dark:text-yellow-400 flex-shrink-0" />
        <span className="font-semibold text-yellow-800 dark:text-yellow-300 text-sm">
          Human Approval Required
        </span>
      </div>

      <div className="mb-3 space-y-1">
        <p className="text-xs text-gray-500 dark:text-gray-400 uppercase font-semibold">Tool</p>
        <span className="inline-block px-2 py-0.5 rounded-full bg-red-100 dark:bg-red-900/40 text-red-700 dark:text-red-300 text-xs font-mono">
          {msg.approval_tool}
        </span>
      </div>

      {argsDisplay !== '(no arguments)' && (
        <div className="mb-4">
          <p className="text-xs text-gray-500 dark:text-gray-400 uppercase font-semibold mb-1">Arguments</p>
          <pre className="text-xs bg-gray-100 dark:bg-gray-800 rounded p-2 overflow-x-auto text-gray-700 dark:text-gray-300 whitespace-pre-wrap">
            {argsDisplay}
          </pre>
        </div>
      )}

      <div className="flex gap-2">
        <button
          onClick={() => onApprove(msg.id)}
          className="flex items-center gap-1.5 px-4 py-2 rounded-lg bg-green-600 hover:bg-green-700 text-white text-sm font-medium transition-colors"
        >
          <CheckCircle className="w-4 h-4" />
          Approve
        </button>
        <button
          onClick={() => onReject(msg.id)}
          className="flex items-center gap-1.5 px-4 py-2 rounded-lg bg-red-600 hover:bg-red-700 text-white text-sm font-medium transition-colors"
        >
          <XCircle className="w-4 h-4" />
          Reject
        </button>
      </div>
    </div>
  );
}

// ─── Chat ─────────────────────────────────────────────────────────────────────

export function Chat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [threadId] = useState(
    () => `thread-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`
  );
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const sendMessage = async (overrideText?: string) => {
    const text = overrideText ?? input.trim();
    if (!text || loading) return;
    if (!overrideText) setInput('');

    const userMsg: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: text,
      timestamp: new Date(),
    };
    setMessages(prev => [...prev, userMsg]);
    setLoading(true);

    try {
      const response = await fetch(`${APP_CONFIG.CUSTOM_BACKEND_URL}/custom/ask`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: text, session_id: threadId }),
      });

      if (!response.ok) throw new Error(`Backend error: ${response.statusText}`);

      const data = await response.json();

      const agentMsg: Message = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: data.answer || 'No response',
        timestamp: new Date(),
        tools_used: data.tools_used || [],
        hitl_pending: data.hitl_pending || false,
        approval_id: data.approval_id,
        approval_tool: data.approval_tool,
        approval_args: data.approval_args,
      };
      setMessages(prev => [...prev, agentMsg]);
    } catch (error) {
      setMessages(prev => [...prev, {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: `❌ Error: ${error instanceof Error ? error.message : 'Failed to connect to backend'}\n\nPlease check that the backend is running on ${APP_CONFIG.CUSTOM_BACKEND_URL}`,
        timestamp: new Date(),
      }]);
    } finally {
      setLoading(false);
    }
  };

  const handleApprove = async (msgId: string) => {
    const msg = messages.find(m => m.id === msgId);
    if (!msg?.approval_id) return;

    // Mark as approved in UI immediately
    setMessages(prev =>
      prev.map(m => m.id === msgId ? { ...m, hitl_resolved: 'approved' } : m)
    );

    try {
      await fetch(`${APP_CONFIG.BACKEND_URL}/hitl/approvals/${msg.approval_id}/approve`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ decision_by: 'user', reason: 'Approved via UI' }),
      });
    } catch {
      // approval call failed — still re-execute, the bypass check will handle it
    }

    // Auto re-send to execute the approved action
    const reExecMsg = msg.approval_args
      ? `Approved. Please execute: ${msg.approval_tool} with arguments ${msg.approval_args}`
      : `Approved. Please proceed with the ${msg.approval_tool} action.`;

    setTimeout(() => sendMessage(reExecMsg), 300);
  };

  const handleReject = async (msgId: string) => {
    const msg = messages.find(m => m.id === msgId);
    if (!msg?.approval_id) return;

    setMessages(prev =>
      prev.map(m => m.id === msgId ? { ...m, hitl_resolved: 'rejected' } : m)
    );

    try {
      await fetch(`${APP_CONFIG.BACKEND_URL}/hitl/approvals/${msg.approval_id}/reject`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ decision_by: 'user', reason: 'Rejected via UI' }),
      });
    } catch { /* ignore */ }
  };

  return (
    <div className="flex flex-col h-[calc(100vh-80px)]">
      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-6 space-y-4 bg-gray-50 dark:bg-gray-900">
        {messages.length === 0 && (
          <div className="text-center py-12">
            <h2 className="text-2xl font-semibold text-gray-700 dark:text-gray-200 mb-4">
              Cisco MCP Agent
            </h2>
            <p className="text-gray-500 dark:text-gray-400 mb-6">
              Manage your Cisco infrastructure using natural language
            </p>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 max-w-4xl mx-auto">
              <div className="bg-white dark:bg-gray-800 p-4 rounded-lg shadow-sm border border-transparent dark:border-gray-700">
                <h3 className="font-semibold mb-2 text-gray-800 dark:text-gray-100">🔍 Queries</h3>
                <p className="text-sm text-gray-600 dark:text-gray-400">How many Intersight servers do I have?</p>
              </div>
              <div className="bg-white dark:bg-gray-800 p-4 rounded-lg shadow-sm border border-transparent dark:border-gray-700">
                <h3 className="font-semibold mb-2 text-gray-800 dark:text-gray-100">🔮 Predictions</h3>
                <p className="text-sm text-gray-600 dark:text-gray-400">Predict CPU usage for the next 2 hours</p>
              </div>
              <div className="bg-white dark:bg-gray-800 p-4 rounded-lg shadow-sm border border-transparent dark:border-gray-700">
                <h3 className="font-semibold mb-2 text-gray-800 dark:text-gray-100">🔍 Anomalies</h3>
                <p className="text-sm text-gray-600 dark:text-gray-400">Is there anything unusual in the system?</p>
              </div>
              <div className="bg-white dark:bg-gray-800 p-4 rounded-lg shadow-sm border border-transparent dark:border-gray-700">
                <h3 className="font-semibold mb-2 text-gray-800 dark:text-gray-100">🏗 Critical Actions</h3>
                <p className="text-sm text-gray-600 dark:text-gray-400">Create tenant PROD — requires approval</p>
              </div>
            </div>
          </div>
        )}

        {messages.map(msg => (
          <div key={msg.id} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div
              className={`max-w-[80%] rounded-lg p-4 ${
                msg.role === 'user'
                  ? 'bg-blue-600 text-white'
                  : 'bg-white dark:bg-gray-800 text-gray-800 dark:text-gray-100 shadow-sm'
              }`}
            >
              <div className="prose prose-sm dark:prose-invert max-w-none">
                {msg.role === 'assistant'
                  ? <ReactMarkdown>{msg.content}</ReactMarkdown>
                  : <p>{msg.content}</p>}
              </div>

              {msg.tools_used && msg.tools_used.length > 0 && (
                <div className="mt-3 pt-3 border-t border-gray-200 dark:border-gray-600">
                  <p className="text-xs text-gray-500 dark:text-gray-400 mb-1">Tools used:</p>
                  <div className="flex flex-wrap gap-1">
                    {msg.tools_used.map((tool, idx) => (
                      <span key={idx} className="px-2 py-1 bg-blue-100 dark:bg-blue-900 text-blue-700 dark:text-blue-300 rounded text-xs font-mono">
                        {tool}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {/* HITL approval card */}
              {msg.role === 'assistant' && msg.hitl_pending && (
                <HitlCard msg={msg} onApprove={handleApprove} onReject={handleReject} />
              )}

              <p className="text-xs mt-2 opacity-60">{msg.timestamp.toLocaleTimeString()}</p>
            </div>
          </div>
        ))}

        {loading && (
          <div className="flex justify-start">
            <div className="bg-white dark:bg-gray-800 rounded-lg p-4 shadow-sm">
              <div className="flex items-center space-x-2">
                <Loader2 className="w-4 h-4 animate-spin text-blue-600 dark:text-blue-400" />
                <span className="text-gray-600 dark:text-gray-300">Processing…</span>
              </div>
            </div>
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <div className="border-t border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-900 p-4">
        <div className="container mx-auto max-w-4xl">
          <div className="flex gap-2">
            <input
              type="text"
              value={input}
              onChange={e => setInput(e.target.value)}
              onKeyDown={e => e.key === 'Enter' && !loading && sendMessage()}
              placeholder="Ask about your Cisco infrastructure…"
              disabled={loading}
              className="flex-1 border border-gray-300 dark:border-gray-600 rounded-lg px-4 py-3 focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-gray-100 dark:disabled:bg-gray-800 bg-white dark:bg-gray-800 text-gray-700 dark:text-gray-200 placeholder-gray-400 dark:placeholder-gray-500"
            />
            <button
              onClick={() => sendMessage()}
              disabled={loading || !input.trim()}
              className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : <Send className="w-5 h-5" />}
            </button>
          </div>
          <p className="text-xs text-gray-500 dark:text-gray-500 mt-2">Session: {threadId}</p>
        </div>
      </div>
    </div>
  );
}
