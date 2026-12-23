"use client";

import { useState, useEffect, useRef } from "react";
import Markdown from "./Markdown";
import ToolResult, { type ToolCall } from "./ToolResult";

// One entry per tool registered in backend/tools/__init__.py
const TOOL_CATEGORIES = [
  {
    category: "🔍 Search & Knowledge",
    tools: [
      { name: "Web Search", prompt: "Search the web for the latest AI news" },
      { name: "Wikipedia", prompt: "Search Wikipedia for quantum computing" },
      { name: "ArXiv Papers", prompt: "Find ArXiv papers on LoRA fine tuning" },
      { name: "Dictionary", prompt: "Look up the word 'ephemeral'" },
      { name: "Stack Overflow", prompt: "Search Stack Overflow for how to reverse a list in Python" },
    ],
  },
  {
    category: "🧮 Math & Finance",
    tools: [
      { name: "Calculator", prompt: "Calculate (125 * 48) / 6" },
      { name: "Statistics", prompt: "Give me statistics for 10, 20, 30, 40, 50" },
      { name: "Percentage", prompt: "What is 15% of 8500?" },
      { name: "Loan EMI", prompt: "Calculate EMI for ₹500000 at 8.5% for 5 years" },
    ],
  },
  {
    category: "🔄 Converters",
    tools: [
      { name: "Unit Converter", prompt: "Convert 5 km to miles" },
      { name: "Currency Converter", prompt: "Convert 100 USD to INR" },
    ],
  },
  {
    category: "💻 Dev Tools",
    tools: [
      { name: "Python Executor", prompt: "Run Python code: print(sum(range(1, 101)))" },
      { name: "JSON Formatter", prompt: 'Format this JSON: {"name":"Asha","age":25}' },
      { name: "Regex Tester", prompt: "Test the regex \\d+ on 'I have 3 cats and 12 dogs'" },
      { name: "Base64", prompt: "Encode 'hello world' in Base64" },
      { name: "Hash Generator", prompt: "Generate a SHA256 hash of 'hello world'" },
    ],
  },
  {
    category: "📅 Date & Time",
    tools: [
      { name: "Current DateTime", prompt: "What is the current time in Tokyo?" },
      { name: "Date Calculator", prompt: "How many days are between 2026-01-01 and 2026-12-31?" },
      { name: "Countdown Timer", prompt: "How many days until 2027-01-01?" },
      { name: "Timezone Converter", prompt: "Convert 2026-12-08 14:30 from Asia/Kolkata to America/New_York" },
    ],
  },
  {
    category: "🌐 Web & Network",
    tools: [
      { name: "Webpage Reader", prompt: "Read and summarize https://example.com" },
      { name: "IP Lookup", prompt: "Look up IP address 8.8.8.8" },
    ],
  },
  {
    category: "🛠️ Utility",
    tools: [
      { name: "Random Generator", prompt: "Generate 5 random numbers between 1 and 100" },
      { name: "Password Checker", prompt: "Check the strength of the password 'Example@123'" },
      { name: "Word Counter", prompt: "Count the words in: The quick brown fox jumps over the lazy dog." },
    ],
  },
];

const TOOL_COUNT = TOOL_CATEGORIES.reduce((total, cat) => total + cat.tools.length, 0);

type Message = {
  role: "user" | "assistant";
  content: string;
  toolCalls?: ToolCall[];
};

export default function Home() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [actualThreadId, setActualThreadId] = useState("");
  const [showTools, setShowTools] = useState(false);
  const [isExample, setIsExample] = useState(false);
  const [accessCode, setAccessCode] = useState("");
  const [needsCode, setNeedsCode] = useState(false);
  const [codeError, setCodeError] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

  useEffect(() => {
    setActualThreadId(crypto.randomUUID());
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const sendMessage = async (text?: string) => {
    const userMessage = text || input.trim();
    if (!userMessage) return;

    setMessages((prev) => [...prev, { role: "user", content: userMessage }]);
    setInput("");
    setIsExample(false);
    setLoading(true);

    try {
      const res = await fetch(`${API_URL}/agent`, {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-Access-Code": accessCode.trim() },
        body: JSON.stringify({ message: userMessage, thread_id: actualThreadId }),
      });
      if (res.status === 401) {
        // Put the question back so it can be re-sent once the code is entered
        setNeedsCode(true);
        setCodeError(accessCode.trim() !== "");
        setMessages((prev) => prev.slice(0, -1));
        setInput(userMessage);
        return;
      }
      const data = await res.json();
      if (!res.ok) {
        const reason = typeof data.detail === "string" ? data.detail : "That request could not be processed.";
        setMessages((prev) => [...prev, { role: "assistant", content: `⚠️ ${reason}` }]);
        return;
      }
      setNeedsCode(false);
      setCodeError(false);
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: data.response, toolCalls: data.tool_calls },
      ]);
    } catch {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: "❌ Error connecting to backend." },
      ]);
    } finally {
      setLoading(false);
    }
  };

  // Fill the input with the tool's example so it can be edited before sending
  const tryTool = (prompt: string) => {
    setInput(prompt);
    setIsExample(true);
    inputRef.current?.focus();
  };

  return (
    <div className="relative flex h-dvh overflow-hidden bg-slate-900 text-slate-100">

      {/* Mobile backdrop */}
      {showTools && (
        <div
          className="fixed inset-0 z-20 bg-black/60 md:hidden"
          onClick={() => setShowTools(false)}
          aria-hidden="true"
        />
      )}

      {/* Sidebar: slide-over drawer on mobile, inline panel on desktop */}
      <div
        className={`${
          showTools ? "w-72 max-w-[85vw]" : "w-0"
        } fixed inset-y-0 left-0 z-30 md:static md:z-auto md:max-w-none transition-all duration-300 overflow-hidden bg-slate-800 border-r border-slate-700 flex-shrink-0`}
      >
        <div className="p-4 h-full w-72 max-w-[85vw] md:max-w-none overflow-y-auto">
          <div className="flex items-start justify-between gap-2">
            <h2 className="text-lg font-bold text-slate-100 mb-1">🧰 Available Tools</h2>
            <button
              type="button"
              onClick={() => setShowTools(false)}
              aria-label="Close tools"
              className="md:hidden -mt-1 rounded-full px-2 py-1 text-xl leading-none text-slate-300 hover:bg-slate-700"
            >
              ×
            </button>
          </div>
          <p className="text-xs text-slate-400 mb-4">Click a tool to try an example</p>
          <div className="space-y-4">
            {TOOL_CATEGORIES.map((cat) => (
              <div key={cat.category}>
                <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">
                  {cat.category}
                </p>
                <div className="flex flex-wrap gap-1">
                  {cat.tools.map((tool) => (
                    <button
                      key={tool.name}
                      type="button"
                      onClick={() => {
                        tryTool(tool.prompt);
                        if (window.innerWidth < 768) setShowTools(false);
                      }}
                      title={tool.prompt}
                      className="cursor-pointer text-xs bg-slate-700 text-slate-300 px-2 py-1 rounded-full transition-colors hover:bg-violet-600 hover:text-white focus-visible:outline-2 focus-visible:outline-violet-400"
                    >
                      {tool.name}
                    </button>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Main Chat Area */}
      <div className="flex flex-col flex-1 min-w-0">

        {/* Header */}
        <div className="flex items-center gap-3 px-3 sm:px-4 py-3 border-b border-slate-700 bg-slate-800">
          <div className="min-w-0">
            <h1 className="text-base sm:text-lg font-bold text-slate-100">Toolmate: <span className="font-normal text-slate-400">Your Everyday AI Sidekick</span></h1>
          </div>
        </div>

        {/* Tools toggle: pinned to the top left of the body */}
        <div className="px-3 sm:px-4 pt-3">
          <button
            onClick={() => setShowTools(!showTools)}
            aria-expanded={showTools}
            className="flex items-center gap-2 whitespace-nowrap rounded-full bg-gradient-to-r from-blue-600 to-violet-600 px-4 py-2 text-sm font-semibold text-white shadow-lg shadow-violet-600/30 transition hover:scale-105 hover:shadow-violet-500/50 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-violet-400"
          >
            <span aria-hidden="true">🧰</span>
            {showTools ? "Hide Tools" : `Explore ${TOOL_COUNT} Tools`}
            <span aria-hidden="true">{showTools ? "←" : "→"}</span>
          </button>
        </div>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-3 sm:p-4 space-y-4">

          {/* Welcome screen */}
          {messages.length === 0 && (
            <div className="flex flex-col items-center justify-center h-full text-center space-y-6 py-12">
              <div>
                <h2 className="text-2xl font-bold text-slate-100 mb-2">What can I help you with?</h2>
                <p className="text-slate-400 text-sm">Switch topics, not windows. All {TOOL_COUNT} tools, right where you are.</p>
              </div>
            </div>
          )}

          {/* Chat messages */}
          {messages.map((msg, i) => (
            <div key={i} className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}>
              <div
                className={`max-w-[90%] sm:max-w-[80%] break-words overflow-x-auto rounded-2xl px-4 py-3 text-sm ${
                  msg.role === "user"
                    ? "bg-blue-600 text-white rounded-br-sm whitespace-pre-wrap"
                    : "bg-slate-700 text-slate-100 rounded-bl-sm"
                }`}
              >
                {msg.role === "user" ? msg.content : <Markdown>{msg.content}</Markdown>}
                {msg.toolCalls && msg.toolCalls.length > 0 && (
                  <div className="mt-3 space-y-2">
                    {msg.toolCalls.map((tc, j) => (
                      <ToolResult key={j} call={tc} />
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}

          {loading && (
            <div className="flex justify-start">
              <div className="bg-slate-700 rounded-2xl rounded-bl-sm px-4 py-3">
                <div className="flex gap-1">
                  <span className="w-2 h-2 bg-slate-400 rounded-full animate-bounce [animation-delay:0ms]" />
                  <span className="w-2 h-2 bg-slate-400 rounded-full animate-bounce [animation-delay:150ms]" />
                  <span className="w-2 h-2 bg-slate-400 rounded-full animate-bounce [animation-delay:300ms]" />
                </div>
              </div>
            </div>
          )}

          <div ref={bottomRef} />
        </div>

        {/* Input */}
        <div className="p-3 sm:p-4 border-t border-slate-700 bg-slate-800">
          {isExample && (
            <p role="status" className="max-w-4xl mx-auto mb-2 text-xs text-violet-300">
              💡 This is just an example to show the format. Edit it with your own values, then press Enter.
            </p>
          )}
          {needsCode && (
            <div className="max-w-4xl mx-auto mb-2">
              <label htmlFor="access-code" className="block mb-1 text-xs text-amber-300">
                🔒 Enter the access code, then press Send.
              </label>
              {codeError && (
                <p role="alert" className="mb-1 text-xs text-red-400">
                  ❌ That access code is incorrect. Please try again.
                </p>
              )}
              <input
                id="access-code"
                type="password"
                autoCapitalize="none"
                autoCorrect="off"
                autoComplete="off"
                value={accessCode}
                onChange={(e) => setAccessCode(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && sendMessage()}
                className="bg-slate-700 text-slate-100 rounded-lg px-3 py-2 text-sm outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          )}
          <div className="flex gap-2 max-w-4xl mx-auto">
            <input
              ref={inputRef}
              type="text"
              value={input}
              onChange={(e) => {
                setInput(e.target.value);
                if (!e.target.value) setIsExample(false);
              }}
              onKeyDown={(e) => e.key === "Enter" && !e.shiftKey && sendMessage()}
              placeholder="Ask anything..."
              className="flex-1 min-w-0 bg-slate-700 text-slate-100 placeholder-slate-400 rounded-xl px-3 sm:px-4 py-3 text-base sm:text-sm outline-none focus:ring-2 focus:ring-blue-500"
            />
            <button
              onClick={() => sendMessage()}
              disabled={loading || !input.trim()}
              className="bg-blue-600 hover:bg-blue-500 disabled:opacity-40 disabled:cursor-not-allowed text-white px-4 sm:px-5 py-3 rounded-xl text-sm font-medium transition-colors"
            >
              Send
            </button>
          </div>
        </div>

      </div>
    </div>
  );
}