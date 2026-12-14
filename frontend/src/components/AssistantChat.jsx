import React, { useState } from "react";
import { Bot, MapPin, Send, ShieldCheck } from "lucide-react";
import { api } from "../api/client";

const QUICK_PROMPTS = [
  "Which vegetarian restaurants are near my Day 2 stops?",
  "Can I fit this trip under my budget?",
  "What indoor places can I visit if it rains?",
  "Which hotels are near my Day 1 stops?",
];

export default function AssistantChat({ trip, onFocusPin }) {
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content: `Hi! I'm your TripWise AI assistant for **${trip.destination}**. Ask me anything about your day-wise stops, vegetarian/Jain restaurants, INR ₹ budget tweaks, or indoor rain-safe options — every answer is strictly grounded in your retrieved trip data.`,
      references: [],
      provider: "grounded",
    },
  ]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);

  const sendQuestion = async (questionText) => {
    const text = (questionText || "").trim();
    if (!text || sending) return;

    setMessages((prev) => [...prev, { role: "user", content: text, references: [] }]);
    setInput("");
    setSending(true);

    try {
      const res = await api.chatAssistant({
        trip_id: trip.id,
        share_slug: trip.share_slug,
        message: text,
      });
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: res.reply,
          references: res.references || [],
          provider: res.provider,
        },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: `Could not reach assistant: ${err.message}`,
          references: [],
          provider: "error",
        },
      ]);
    } finally {
      setSending(false);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    sendQuestion(input);
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      if (e.nativeEvent?.isComposing) return;
      e.preventDefault();
      sendQuestion(input);
    }
  };

  return (
    <aside className="flex h-full flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-xs">
      <div className="flex items-center justify-between border-b border-slate-100 bg-slate-900 px-4 py-3 text-white">
        <div className="flex items-center gap-2">
          <Bot className="h-5 w-5 text-teal-400" />
          <div>
            <h3 className="text-sm font-bold">AI Travel Assistant</h3>
            <p className="flex items-center gap-1 text-[11px] text-slate-300">
              <ShieldCheck className="h-3 w-3 text-teal-400" /> Grounded in retrieved data (no hallucinated prices)
            </p>
          </div>
        </div>
      </div>

      {/* Starter Prompt Pills */}
      <div className="flex flex-wrap gap-1.5 border-b border-slate-100 bg-slate-50 px-3 py-2.5">
        {QUICK_PROMPTS.map((q) => (
          <button
            key={q}
            type="button"
            disabled={sending}
            onClick={() => sendQuestion(q)}
            className="rounded-full border border-slate-200 bg-white px-2.5 py-1 text-left text-[11px] font-medium text-slate-700 hover:border-blue-300 hover:bg-blue-50"
          >
            {q}
          </button>
        ))}
      </div>

      {/* Messages List */}
      <div className="scrollable-panel flex-1 space-y-3 overflow-y-auto p-4" style={{ maxHeight: "420px" }}>
        {messages.map((msg, idx) => (
          <div
            key={idx}
            className={`flex flex-col ${msg.role === "user" ? "items-end" : "items-start"}`}
          >
            <div
              className={`max-w-[92%] whitespace-pre-line rounded-2xl px-3.5 py-2.5 text-sm leading-relaxed ${
                msg.role === "user"
                  ? "bg-blue-600 text-white"
                  : "border border-slate-200 bg-slate-50 text-slate-800"
              }`}
            >
              {msg.content}
            </div>

            {msg.references && msg.references.length > 0 && (
              <div className="mt-1.5 flex flex-wrap gap-1.5">
                {msg.references.map((ref) => (
                  <button
                    key={ref.place_id}
                    type="button"
                    onClick={() => onFocusPin(ref)}
                    className="inline-flex items-center gap-1 rounded-full bg-teal-50 px-2.5 py-1 text-xs font-semibold text-teal-800 ring-1 ring-teal-200 hover:bg-teal-100"
                  >
                    <MapPin className="h-3 w-3" />
                    {ref.name}
                    {ref.day_number ? ` (Day ${ref.day_number})` : ""}
                  </button>
                ))}
              </div>
            )}
          </div>
        ))}

        {sending && (
          <div className="text-xs font-medium text-slate-500">Checking trip &amp; place data...</div>
        )}
      </div>

      {/* Chat Input */}
      <form onSubmit={handleSubmit} className="flex items-center gap-2 border-t border-slate-200 p-3">
        <label htmlFor="assistant-chat-input" className="sr-only">
          Ask a question about your trip
        </label>
        <input
          id="assistant-chat-input"
          name="question"
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask about Day 2 food, rain plans, or ₹ budget..."
          className="min-w-0 flex-1 rounded-xl border border-slate-300 px-3 py-2 text-sm text-slate-900"
        />
        <button
          type="submit"
          disabled={sending || !input.trim()}
          aria-label="Send message"
          className="inline-flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-blue-600 text-white hover:bg-blue-700 disabled:opacity-50"
        >
          <Send className="h-4 w-4" />
        </button>
      </form>
    </aside>
  );
}
