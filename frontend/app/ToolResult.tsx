"use client";

import { useState, type ReactNode } from "react";
import SourceWarning from "./SourceWarning";

export type ToolCall = { tool: string; input: string; output: string };

// Keys are the tool names registered in backend/tools
const LABELS: Record<string, string> = {
  tavily_search_results_json: "🔍 Web Search",
  wikipedia_search: "📚 Wikipedia",
  arxiv_search: "📄 ArXiv Papers",
  dictionary_lookup: "📖 Dictionary",
  stackoverflow_search: "💬 Stack Overflow",
  calculator: "🧮 Calculator",
  statistics_calculator: "📊 Statistics",
  percentage_calculator: "％ Percentage",
  loan_emi_calculator: "🏦 Loan EMI",
  unit_converter: "📏 Unit Converter",
  currency_converter: "💱 Currency Converter",
  python_code_executor: "🐍 Python Output",
  json_formatter: "🗂️ JSON Formatter",
  base64_tool: "🔐 Base64",
  hash_generator: "#️⃣ Hash Generator",
  regex_tester: "🔎 Regex Tester",
  get_current_datetime: "🕒 Date & Time",
  timezone_converter: "🌍 Timezone Converter",
  date_calculator: "📅 Date Calculator",
  countdown_to_date: "⏳ Countdown",
  webpage_reader: "🌐 Webpage Reader",
  ip_lookup: "📍 IP Lookup",
  random_generator: "🎲 Random Generator",
  password_checker: "🛡️ Password Checker",
  word_counter: "🔤 Word Counter",
};

// Long reference material starts collapsed; direct answers start open
const COLLAPSED = new Set([
  "tavily_search_results_json",
  "wikipedia_search",
  "webpage_reader",
]);

const lines = (text: string) => text.split("\n").filter((line) => line.trim());

const prettyMath = (text: string) =>
  text.replace(/\*\*/g, "^").replace(/\*/g, "×").replace(/ ?\/ ?/g, " ÷ ");

// 1000.0 -> 1,000 (anything that is not a plain number is left alone)
const prettyNumber = (text: string) =>
  /^-?\d+(\.\d+)?$/.test(text)
    ? Number(text).toLocaleString("en-US", { maximumFractionDigits: 10 })
    : text;

function Hero({ question, answer, note }: { question?: string; answer: string; note?: string }) {
  return (
    <div className="rounded-lg bg-gradient-to-br from-blue-600/25 to-violet-600/25 p-4 text-center">
      {question && <p className="font-mono text-sm text-slate-300">{question}</p>}
      <p className="mt-1 text-2xl font-bold text-white break-words">{answer}</p>
      {note && <p className="mt-2 text-xs text-slate-400">{note}</p>}
    </div>
  );
}

function Tiles({ rows }: { rows: string[] }) {
  return (
    <div className="grid grid-cols-2 gap-2">
      {rows.map((row, i) => {
        const at = row.indexOf(":");
        const label = at > 0 ? row.slice(0, at).trim().replace(/_/g, " ") : "";
        const value = at > 0 ? row.slice(at + 1).trim() : row.trim();
        return (
          <div key={i} className="rounded-lg bg-slate-900 px-3 py-2">
            {label && <p className="text-[10px] uppercase tracking-wider text-slate-400">{label}</p>}
            <p className="text-sm font-semibold text-white break-words">{prettyNumber(value)}</p>
          </div>
        );
      })}
    </div>
  );
}

function CodeBox({ text }: { text: string }) {
  const [copied, setCopied] = useState(false);
  return (
    <div className="relative rounded-lg bg-slate-900">
      <button
        type="button"
        onClick={() => navigator.clipboard.writeText(text).then(() => setCopied(true))}
        className="absolute right-2 top-2 cursor-pointer rounded bg-slate-700 px-2 py-1 text-[10px] text-slate-200 hover:bg-violet-600"
      >
        {copied ? "Copied ✓" : "Copy"}
      </button>
      <pre className="max-h-64 overflow-auto whitespace-pre-wrap break-all p-3 pr-20 font-mono text-xs text-emerald-300">{text}</pre>
    </div>
  );
}

function Chips({ items }: { items: string[] }) {
  return (
    <div className="flex flex-wrap gap-2">
      {items.map((item, i) => (
        <span key={i} className="rounded-lg bg-slate-900 px-3 py-1 font-mono text-sm font-semibold text-violet-200">{item}</span>
      ))}
    </div>
  );
}

function LinkCard({ title, url, children }: { title: string; url?: string; children?: ReactNode }) {
  const safe = url && /^https?:\/\//.test(url) ? url : undefined;
  return (
    <div className="rounded-lg bg-slate-900 p-3">
      {safe ? (
        <a href={safe} target="_blank" rel="noopener noreferrer" className="text-sm font-semibold text-sky-300 hover:underline">{title} ↗</a>
      ) : (
        <p className="text-sm font-semibold text-white">{title}</p>
      )}
      {children}
      <SourceWarning url={safe} />
    </div>
  );
}

const Plain = ({ text }: { text: string }) => (
  <p className="max-h-64 overflow-auto whitespace-pre-wrap break-words rounded-lg bg-slate-900 p-3 text-xs text-slate-300">{text}</p>
);

// Turns each tool's text output into a visual layout. Unrecognised text falls back to Plain.
function body(tool: string, output: string): ReactNode {
  if (/^(Error|Invalid|Unknown|Could not|[\w ]+ error:)/i.test(output)) {
    return <p className="rounded-lg bg-red-500/15 p-3 text-xs text-red-300">⚠️ {output}</p>;
  }

  const rows = lines(output);

  switch (tool) {
    case "calculator":
    case "percentage_calculator":
    case "unit_converter":
    case "currency_converter":
    case "date_calculator": {
      const what = rows[0]?.match(/^(.+) is (-?[\d.]+%) of (.+)$/);
      if (what) return <Hero question={`${what[1]} of ${what[3]}`} answer={what[2]} />;
      const days = rows[0]?.match(/^(Days between .+): (.+)$/);
      if (days) return <Hero question={days[1]} answer={days[2]} />;
      const at = rows[0]?.lastIndexOf(" = ") ?? -1;
      if (at < 0) break;
      const question = rows[0].slice(0, at);
      return (
        <Hero
          question={tool === "calculator" ? prettyMath(question) : question}
          answer={`= ${prettyNumber(rows[0].slice(at + 3))}`}
          note={rows[1]}
        />
      );
    }
    case "timezone_converter": {
      const [from, to] = output.split(" → ");
      if (to) return <Hero question={from} answer={to} />;
      break;
    }
    case "get_current_datetime": {
      const m = output.match(/^Current time in (.+): (\S+) (\S+) (\S+) \(Day: (\w+)\)/);
      if (m) return <Hero question={`${m[1]} (${m[4]})`} answer={m[3]} note={`${m[5]}, ${m[2]}`} />;
      break;
    }
    case "countdown_to_date": {
      const m = output.match(/^Countdown to (.+): (.+)$/);
      return m ? <Hero question={`Until ${m[1]}`} answer={m[2]} /> : <Hero answer={output} />;
    }
    case "statistics_calculator":
    case "ip_lookup":
    case "word_counter":
      return <Tiles rows={rows} />;
    case "loan_emi_calculator":
      return (
        <div className="space-y-2">
          <Hero question="Monthly EMI" answer={rows[0].replace(/^EMI: /, "")} />
          <Tiles rows={rows.slice(1)} />
        </div>
      );
    case "password_checker": {
      const m = rows[0]?.match(/^Strength: (.+) \((\d)\/6\)$/);
      if (!m) break;
      const score = Number(m[2]);
      const colour = score <= 2 ? "bg-red-500" : score <= 3 ? "bg-yellow-400" : "bg-emerald-500";
      return (
        <div className="rounded-lg bg-slate-900 p-3">
          <p className="font-bold text-white">{m[1]} <span className="text-xs font-normal text-slate-400">{score}/6</span></p>
          <div className="my-2 flex gap-1">
            {[0, 1, 2, 3, 4, 5].map((i) => (
              <span key={i} className={`h-2 flex-1 rounded-full ${i < score ? colour : "bg-slate-700"}`} />
            ))}
          </div>
          {rows.slice(1).map((row) => <p key={row} className="text-xs text-slate-300">{row}</p>)}
        </div>
      );
    }
    case "base64_tool":
    case "hash_generator":
    case "json_formatter": {
      const at = output.indexOf(":\n");
      if (at < 0) break;
      return (
        <div className="space-y-1">
          <p className="text-xs font-semibold text-slate-400">{output.slice(0, at)}</p>
          <CodeBox text={output.slice(at + 2)} />
        </div>
      );
    }
    case "python_code_executor":
      return <CodeBox text={output.trimEnd()} />;
    case "regex_tester": {
      const matches = rows.slice(1).map((row) => row.replace(/^\s*\[\d+\] /, ""));
      if (!matches.length) break;
      return (
        <div className="space-y-2">
          <p className="text-xs text-slate-400">{rows[0]}</p>
          <Chips items={matches} />
        </div>
      );
    }
    case "random_generator": {
      const list = output.match(/^Random \w+: \[(.*)\]$/);
      return <Chips items={list ? list[1].split(", ") : rows} />;
    }
    case "dictionary_lookup":
      return (
        <div className="space-y-1 rounded-lg bg-slate-900 p-3">
          <p className="text-lg font-bold text-white">{rows[0].replace(/^Word: /, "")}</p>
          {rows.slice(1).map((row, i) =>
            row.startsWith("  Example:") ? (
              <p key={i} className="pl-3 text-xs italic text-slate-400">{row.trim()}</p>
            ) : (
              <p key={i} className="text-sm text-slate-200">{row}</p>
            )
          )}
        </div>
      );
    case "arxiv_search": {
      const papers = [...output.matchAll(/Title: ([\s\S]*?)\nAuthors: (.*)\nSummary: ([\s\S]*?)\nURL: (\S+)/g)];
      if (!papers.length) break;
      return (
        <div className="space-y-2">
          {papers.map(([, title, authors, summary, url]) => (
            <LinkCard key={url} title={title} url={url}>
              <p className="text-xs text-violet-300">{authors}</p>
              <p className="mt-1 line-clamp-3 text-xs text-slate-400">{summary}</p>
            </LinkCard>
          ))}
        </div>
      );
    }
    case "stackoverflow_search": {
      const posts = [...output.matchAll(/Q: (.*)\nVotes: (-?\d+) \| Answers: (\d+) \| Link: (\S+)/g)];
      if (!posts.length) break;
      // The Stack Exchange API returns HTML-escaped titles
      const decode = (s: string) =>
        s.replace(/&#39;/g, "'").replace(/&quot;/g, '"').replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&amp;/g, "&");
      return (
        <div className="space-y-2">
          {posts.map(([, title, votes, answers, url]) => (
            <LinkCard key={url} title={decode(title)} url={url}>
              <p className="mt-1 text-xs text-slate-400">▲ {votes} votes · {answers} answers</p>
            </LinkCard>
          ))}
        </div>
      );
    }
    case "tavily_search_results_json": {
      try {
        const results: { title?: string; url: string; content: string }[] = JSON.parse(output);
        return (
          <div className="space-y-2">
            {results.map((r) => (
              <LinkCard key={r.url} title={r.title || new URL(r.url).hostname} url={r.url}>
                <p className="mt-1 line-clamp-2 text-xs text-slate-400">{r.content}</p>
              </LinkCard>
            ))}
          </div>
        );
      } catch {
        break; // not JSON (for example, cut off by the backend length limit)
      }
    }
  }

  return <Plain text={output} />;
}

export default function ToolResult({ call }: { call: ToolCall }) {
  return (
    <details open={!COLLAPSED.has(call.tool)} className="rounded-xl bg-slate-800 p-2 text-xs">
      <summary className="cursor-pointer font-medium text-emerald-400">
        {LABELS[call.tool] ?? `🔧 ${call.tool}`}
      </summary>
      <div className="mt-2 whitespace-normal">{body(call.tool, call.output)}</div>
    </details>
  );
}
