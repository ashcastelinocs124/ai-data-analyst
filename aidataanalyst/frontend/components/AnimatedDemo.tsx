"use client";

import { useState, useEffect } from "react";

const STAGES = ["upload", "analyze", "output"] as const;
type Stage = (typeof STAGES)[number];

const STAGE_DURATION = 4000;

const STAGE_META: Record<Stage, { label: string }> = {
  upload: { label: "Upload" },
  analyze: { label: "Analyzing" },
  output: { label: "Results" },
};

/* ---- Typing effect hook ---- */
function useTypewriter(text: string, active: boolean, speed = 28) {
  const [displayed, setDisplayed] = useState("");
  useEffect(() => {
    if (!active) {
      setDisplayed("");
      return;
    }
    let i = 0;
    setDisplayed("");
    const id = setInterval(() => {
      i++;
      setDisplayed(text.slice(0, i));
      if (i >= text.length) clearInterval(id);
    }, speed);
    return () => clearInterval(id);
  }, [text, active, speed]);
  return displayed;
}

/* ========== Upload Stage ========== */
function UploadStage({ visible }: { visible: boolean }) {
  const [step, setStep] = useState(0);

  useEffect(() => {
    if (!visible) {
      setStep(0);
      return;
    }
    const t1 = setTimeout(() => setStep(1), 400);
    const t2 = setTimeout(() => setStep(2), 1400);
    const t3 = setTimeout(() => setStep(3), 2200);
    return () => {
      clearTimeout(t1);
      clearTimeout(t2);
      clearTimeout(t3);
    };
  }, [visible]);

  return (
    <div className={`absolute inset-0 flex items-center justify-center transition-all duration-500 ${visible ? "opacity-100 translate-y-0" : "opacity-0 translate-y-4 pointer-events-none"}`}>
      <div className="w-full max-w-md px-6">
        {/* Drop zone */}
        <div
          className={`border-2 border-dashed rounded-2xl p-10 text-center transition-all duration-500 ${
            step >= 1 && step < 3
              ? "border-green-500 bg-green-500/10 scale-[1.02]"
              : "border-green-800/40 bg-green-900/15"
          }`}
        >
          <div className={`relative mx-auto w-16 h-20 mb-4 transition-all duration-700 ${step >= 1 ? "opacity-100 translate-y-0" : "opacity-0 -translate-y-8"}`}>
            <div className="absolute inset-0 bg-green-900/40 rounded-lg border border-green-700/40 flex flex-col items-center justify-center">
              <svg className="w-7 h-7 text-green-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m2.25 0H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z" />
              </svg>
              <span className="text-[9px] font-bold text-green-400 mt-0.5">CSV</span>
            </div>
            {step >= 2 && (
              <div className="absolute -inset-3 bg-green-500/15 rounded-2xl blur-xl animate-pulse" />
            )}
          </div>

          <p className={`text-sm transition-all duration-500 ${step >= 2 ? "text-green-400 font-medium" : "text-gray-500"}`}>
            {step < 1 && "Drop a file here to begin"}
            {step === 1 && "Drop it right here..."}
            {step >= 2 && "sales_data.csv uploaded!"}
          </p>
        </div>

        <div className={`mt-4 flex items-center gap-3 p-3 rounded-xl border transition-all duration-500 ${step >= 3 ? "opacity-100 translate-y-0 border-green-800/40 bg-green-900/20" : "opacity-0 translate-y-3 border-transparent"}`}>
          <div className="w-9 h-9 rounded-lg bg-green-900/40 flex items-center justify-center text-xs font-bold text-green-400">
            CSV
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-sm text-green-200 truncate">sales_data.csv</p>
            <p className="text-xs text-gray-500">12,847 rows &middot; 15 columns</p>
          </div>
          <svg className="w-5 h-5 text-green-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M4.5 12.75l6 6 9-13.5" />
          </svg>
        </div>
      </div>
    </div>
  );
}

/* ========== Analyze Stage ========== */
function AnalyzeStage({ visible }: { visible: boolean }) {
  const [codeLines, setCodeLines] = useState(0);
  const [iteration, setIteration] = useState(0);

  const code = [
    "import pandas as pd",
    "import matplotlib.pyplot as plt",
    "",
    "df = pd.read_csv('sales_data.csv')",
    "summary = df.describe()",
    "revenue = df.groupby('region')['revenue'].sum()",
    "",
    "plt.figure(figsize=(10, 6))",
    "revenue.plot(kind='bar', color='#22c55e')",
    "plt.title('Revenue by Region')",
    "plt.savefig('chart_001.png')",
  ];

  useEffect(() => {
    if (!visible) {
      setCodeLines(0);
      setIteration(0);
      return;
    }
    let line = 0;
    const id = setInterval(() => {
      line++;
      setCodeLines(line);
      if (line >= code.length) clearInterval(id);
    }, 220);
    const it1 = setTimeout(() => setIteration(1), 800);
    const it2 = setTimeout(() => setIteration(2), 2000);
    const it3 = setTimeout(() => setIteration(3), 3200);
    return () => {
      clearInterval(id);
      clearTimeout(it1);
      clearTimeout(it2);
      clearTimeout(it3);
    };
  }, [visible, code.length]);

  return (
    <div className={`absolute inset-0 flex transition-all duration-500 ${visible ? "opacity-100 translate-y-0" : "opacity-0 translate-y-4 pointer-events-none"}`}>
      {/* Left: code editor */}
      <div className="flex-1 flex flex-col border-r border-green-800/25">
        <div className="flex items-center gap-2 px-4 py-2.5 border-b border-green-800/25 bg-green-900/20">
          <div className="w-2.5 h-2.5 rounded-full bg-green-700/50" />
          <span className="text-[10px] text-gray-500 font-mono">sandbox_exec.py</span>
        </div>
        <div className="flex-1 p-4 font-mono text-[11px] leading-5 overflow-hidden">
          {code.slice(0, codeLines).map((line, i) => (
            <div key={i} className="flex gap-3">
              <span className="w-5 text-right text-green-900/60 select-none">{i + 1}</span>
              <span className={`${
                line.startsWith("import") ? "text-green-400" :
                line.startsWith("#") ? "text-gray-600" :
                line.includes("'") ? "text-green-300" :
                line.startsWith("plt.") || line.startsWith("revenue.") ? "text-green-200/70" :
                "text-green-300/60"
              }`}>
                {line || "\u00A0"}
              </span>
            </div>
          ))}
          {codeLines < code.length && (
            <div className="flex gap-3">
              <span className="w-5 text-right text-green-900/60">{codeLines + 1}</span>
              <span className="w-2 h-4 bg-green-500 animate-pulse" />
            </div>
          )}
        </div>
      </div>

      {/* Right: status panel */}
      <div className="w-52 flex flex-col p-4 gap-3">
        <div className="text-[10px] text-gray-500 uppercase tracking-wider font-semibold mb-1">Agent Status</div>

        {[
          { label: "Parsing data" },
          { label: "Running statistics" },
          { label: "Generating charts" },
        ].map((step, i) => (
          <div key={i} className={`flex items-center gap-2.5 p-2.5 rounded-lg border transition-all duration-500 ${
            iteration > i
              ? "border-green-700/30 bg-green-900/20"
              : iteration === i
                ? "border-green-600/40 bg-green-800/20"
                : "border-green-900/20 bg-transparent"
          }`}>
            {iteration > i ? (
              <svg className="w-4 h-4 text-green-500 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M4.5 12.75l6 6 9-13.5" />
              </svg>
            ) : iteration === i ? (
              <div className="w-4 h-4 border-2 border-green-500 border-t-transparent rounded-full animate-spin shrink-0" />
            ) : (
              <div className="w-4 h-4 rounded-full border border-green-900/40 shrink-0" />
            )}
            <span className={`text-xs transition-colors duration-300 ${
              iteration > i ? "text-green-400" : iteration === i ? "text-green-300" : "text-gray-600"
            }`}>
              {step.label}
            </span>
          </div>
        ))}

        <div className="mt-auto">
          <div className="flex justify-between text-[10px] mb-1">
            <span className="text-gray-500">Progress</span>
            <span className="text-green-400">{Math.min(Math.round((iteration / 3) * 100), 100)}%</span>
          </div>
          <div className="h-1.5 rounded-full bg-green-900/30 overflow-hidden">
            <div
              className="h-full rounded-full bg-gradient-to-r from-green-600 to-green-400 transition-all duration-1000 ease-out"
              style={{ width: `${Math.min((iteration / 3) * 100, 100)}%` }}
            />
          </div>
        </div>
      </div>
    </div>
  );
}

/* ========== Output Stage ========== */
function OutputStage({ visible }: { visible: boolean }) {
  const summary = "Revenue increased 23% in Q4. The West Coast region leads with $4.2M. Electronics is the top category at 34% of total sales.";
  const typed = useTypewriter(summary, visible, 18);
  const [showChart, setShowChart] = useState(false);
  const [showInsights, setShowInsights] = useState(false);

  useEffect(() => {
    if (!visible) {
      setShowChart(false);
      setShowInsights(false);
      return;
    }
    const t1 = setTimeout(() => setShowChart(true), 1200);
    const t2 = setTimeout(() => setShowInsights(true), 2400);
    return () => {
      clearTimeout(t1);
      clearTimeout(t2);
    };
  }, [visible]);

  return (
    <div className={`absolute inset-0 flex flex-col p-5 transition-all duration-500 ${visible ? "opacity-100 translate-y-0" : "opacity-0 translate-y-4 pointer-events-none"}`}>
      <div className="flex gap-3 mb-4">
        <div className="w-7 h-7 rounded-lg bg-gradient-to-br from-green-400 to-emerald-600 flex items-center justify-center shrink-0 mt-0.5">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
            <path d="M9.813 15.904L9 18.75l-.813-2.846a4.5 4.5 0 00-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 003.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 003.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 00-3.09 3.09z" />
          </svg>
        </div>
        <div className="bg-green-900/20 border border-green-800/25 rounded-2xl rounded-tl-sm px-4 py-3 max-w-sm">
          <p className="text-[13px] text-green-100/80 leading-relaxed">
            {typed}
            {typed.length < summary.length && <span className="inline-block w-0.5 h-3.5 bg-green-400 ml-0.5 animate-pulse align-middle" />}
          </p>
        </div>
      </div>

      <div className="flex gap-4 flex-1 min-h-0">
        <div className={`flex-1 rounded-xl border border-green-800/25 bg-green-900/15 p-4 transition-all duration-700 ${showChart ? "opacity-100 translate-y-0" : "opacity-0 translate-y-4"}`}>
          <div className="text-[10px] text-gray-500 mb-3 font-medium">Revenue by Region</div>
          <div className="flex items-end gap-3 h-[calc(100%-24px)] pb-1 px-2">
            {[
              { label: "West", h: "82%", val: "$4.2M" },
              { label: "East", h: "61%", val: "$3.1M" },
              { label: "South", h: "48%", val: "$2.4M" },
              { label: "North", h: "35%", val: "$1.8M" },
              { label: "Central", h: "28%", val: "$1.4M" },
            ].map((bar, i) => (
              <div key={bar.label} className="flex-1 flex flex-col items-center gap-1 h-full justify-end">
                <span className={`text-[9px] text-green-400/70 transition-opacity duration-500 ${showChart ? "opacity-100" : "opacity-0"}`}
                  style={{ transitionDelay: `${i * 150 + 400}ms` }}
                >
                  {bar.val}
                </span>
                <div
                  className="w-full rounded-t-md bg-gradient-to-t from-green-600 to-green-400 transition-all duration-1000 ease-out"
                  style={{
                    height: showChart ? bar.h : "0%",
                    transitionDelay: `${i * 120}ms`,
                  }}
                />
                <span className="text-[9px] text-gray-600">{bar.label}</span>
              </div>
            ))}
          </div>
        </div>

        <div className={`w-44 flex flex-col gap-2 transition-all duration-700 ${showInsights ? "opacity-100 translate-y-0" : "opacity-0 translate-y-4"}`}>
          <div className="text-[10px] text-gray-500 font-medium mb-1">Key Findings</div>
          {[
            { metric: "+23%", label: "Q4 Revenue Growth" },
            { metric: "$4.2M", label: "Top Region (West)" },
            { metric: "34%", label: "Electronics Share" },
          ].map((insight, i) => (
            <div
              key={insight.label}
              className="p-3 rounded-lg border border-green-800/25 bg-green-900/15 transition-all duration-500"
              style={{ transitionDelay: `${i * 200}ms` }}
            >
              <div className="text-lg font-bold text-green-400 font-[family-name:var(--font-heading)]">
                {insight.metric}
              </div>
              <div className="text-[10px] text-gray-500 mt-0.5">{insight.label}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

/* ========== Main Demo Component ========== */
export default function AnimatedDemo() {
  const [active, setActive] = useState<Stage>("upload");
  const [progress, setProgress] = useState(0);

  useEffect(() => {
    const interval = setInterval(() => {
      setActive((prev) => {
        const idx = STAGES.indexOf(prev);
        return STAGES[(idx + 1) % STAGES.length];
      });
      setProgress(0);
    }, STAGE_DURATION);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    const tick = setInterval(() => {
      setProgress((p) => Math.min(p + 1, 100));
    }, STAGE_DURATION / 100);
    return () => clearInterval(tick);
  }, [active]);

  return (
    <div className="relative rounded-2xl border border-green-800/30 bg-[#0c1a15]/80 backdrop-blur-md overflow-hidden shadow-[0_-20px_80px_rgba(34,197,94,0.06)]">
      {/* Window chrome */}
      <div className="flex items-center justify-between px-5 py-3 border-b border-green-800/25 bg-green-900/15">
        <div className="flex items-center gap-2">
          <div className="w-3 h-3 rounded-full bg-red-500/40" />
          <div className="w-3 h-3 rounded-full bg-yellow-500/40" />
          <div className="w-3 h-3 rounded-full bg-green-500/40" />
        </div>

        {/* Stage indicators */}
        <div className="flex items-center gap-1">
          {STAGES.map((stage, i) => (
            <button
              key={stage}
              onClick={() => { setActive(stage); setProgress(0); }}
              className={`flex items-center gap-1.5 px-3 py-1 rounded-full text-[11px] font-medium transition-all duration-300 ${
                active === stage
                  ? "bg-green-800/30 text-green-400"
                  : "text-gray-500 hover:text-gray-400"
              }`}
            >
              <span className={`w-1.5 h-1.5 rounded-full transition-colors duration-300 ${
                active === stage ? "bg-green-400" :
                STAGES.indexOf(active) > i ? "bg-green-600" : "bg-gray-600"
              }`} />
              {STAGE_META[stage].label}
            </button>
          ))}
        </div>

        <span className="text-[10px] text-gray-600 font-mono">sage.app</span>
      </div>

      {/* Stage progress bar */}
      <div className="h-[2px] bg-green-900/20">
        <div
          className="h-full bg-gradient-to-r from-green-600 to-green-400 transition-[width] duration-100 linear"
          style={{ width: `${progress}%` }}
        />
      </div>

      {/* Demo viewport */}
      <div className="relative h-[380px] overflow-hidden">
        <UploadStage visible={active === "upload"} />
        <AnalyzeStage visible={active === "analyze"} />
        <OutputStage visible={active === "output"} />
      </div>
    </div>
  );
}
