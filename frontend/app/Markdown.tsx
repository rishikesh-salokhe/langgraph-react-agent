import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";
import "katex/dist/katex.min.css";
import SourceWarning from "./SourceWarning";

// remark-math reads $$ only, so convert \( \) and \[ \].
// Single $ stays off so prices like $100 are not treated as math.
const normalizeMath = (text: string) =>
  text
    .replace(/\\\[([\s\S]*?)\\\]/g, (_, math) => `\n$$\n${math.trim()}\n$$\n`)
    .replace(/\\\(([\s\S]*?)\\\)/g, (_, math) => `$$${math}$$`);

export default function Markdown({ children }: { children: string }) {
  return (
    <div className="space-y-3 leading-relaxed break-words">
      <ReactMarkdown
        remarkPlugins={[remarkGfm, [remarkMath, { singleDollarTextMath: false }]]}
        rehypePlugins={[rehypeKatex]}
        components={{
          h1: ({ children }) => <h3 className="text-base font-bold text-white">{children}</h3>,
          h2: ({ children }) => <h3 className="text-base font-bold text-white">{children}</h3>,
          h3: ({ children }) => <h3 className="font-bold text-white">{children}</h3>,
          strong: ({ children }) => <strong className="font-semibold text-white">{children}</strong>,
          ul: ({ children }) => <ul className="list-disc space-y-1 pl-5">{children}</ul>,
          ol: ({ children, start }) => (
            <ol start={start} className="list-decimal space-y-2 pl-5">{children}</ol>
          ),
          a: ({ children, href }) => (
            <>
              <a href={href} target="_blank" rel="noopener noreferrer" className="text-sky-300 underline underline-offset-2 hover:text-sky-200">
                {children}
              </a>
              <SourceWarning url={href} />
            </>
          ),
          pre: ({ children }) => (
            <pre className="overflow-x-auto rounded-lg bg-slate-900 p-3 text-xs">{children}</pre>
          ),
          code: ({ children }) => <code className="font-mono text-violet-200">{children}</code>,
          table: ({ children }) => (
            <div className="overflow-x-auto"><table className="w-full border-collapse text-left">{children}</table></div>
          ),
          th: ({ children }) => <th className="border border-slate-600 bg-slate-800 px-2 py-1">{children}</th>,
          td: ({ children }) => <td className="border border-slate-600 px-2 py-1">{children}</td>,
        }}
      >
        {normalizeMath(children)}
      </ReactMarkdown>
    </div>
  );
}
