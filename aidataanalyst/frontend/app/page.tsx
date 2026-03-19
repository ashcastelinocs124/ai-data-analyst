import Link from "next/link";
import AnimatedDemo from "@/components/AnimatedDemo";

/* ── Navbar ── */
function Navbar() {
  return (
    <nav className="fixed top-0 left-0 right-0 z-50 flex items-center justify-between px-8 py-4 bg-[#071210]/80 backdrop-blur-xl border-b border-green-900/20">
      <div className="flex items-center gap-2.5">
        <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-green-400 to-emerald-600 flex items-center justify-center">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
            <path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z" />
            <polyline points="7.5 4.21 12 6.81 16.5 4.21" />
            <line x1="12" y1="22.08" x2="12" y2="6.81" />
          </svg>
        </div>
        <span className="text-white font-semibold text-lg tracking-tight font-[family-name:var(--font-heading)]">
          Sage
        </span>
      </div>

      <div className="hidden md:flex items-center gap-8">
        <a href="#features" className="text-sm text-gray-400 hover:text-white transition-colors duration-200">Features</a>
        <a href="#how-it-works" className="text-sm text-gray-400 hover:text-white transition-colors duration-200">How It Works</a>
        <a href="#security" className="text-sm text-gray-400 hover:text-white transition-colors duration-200">Security</a>
      </div>

      <div className="flex items-center gap-3">
        <a
          href="https://github.com/ashcastelinocs124/ai-data-analyst"
          target="_blank"
          rel="noopener noreferrer"
          className="hidden sm:inline-flex px-4 py-2 text-sm text-gray-400 hover:text-white border border-green-800/40 hover:border-green-600/50 rounded-full transition-all duration-200"
        >
          GitHub
        </a>
        <Link
          href="/app"
          className="px-5 py-2.5 bg-green-500 hover:bg-green-400 text-black text-sm font-semibold rounded-full transition-all duration-200 hover:shadow-[0_0_24px_rgba(34,197,94,0.35)]"
        >
          Get Started
        </Link>
      </div>
    </nav>
  );
}

/* ── Section Label ── */
function SectionLabel({ children }: { children: string }) {
  return (
    <div className="flex items-center justify-center gap-3 mb-6">
      <div className="h-px w-8 bg-green-700/40" />
      <span className="text-xs tracking-[0.2em] uppercase text-green-500 font-mono font-medium">
        [ {children} ]
      </span>
      <div className="h-px w-8 bg-green-700/40" />
    </div>
  );
}

/* ── Hero ── */
function HeroSection() {
  return (
    <section className="relative min-h-screen flex flex-col items-center justify-center text-center px-6 overflow-hidden">
      <div className="nebula-bg" />

      {/* Subtle grid overlay */}
      <div
        className="absolute inset-0 opacity-[0.03]"
        style={{
          backgroundImage: `linear-gradient(rgba(255,255,255,0.08) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.08) 1px, transparent 1px)`,
          backgroundSize: "60px 60px",
        }}
      />

      {/* Light streaks */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute top-[15%] left-[10%] w-[600px] h-[2px] bg-gradient-to-r from-transparent via-green-500/20 to-transparent rotate-[25deg] animate-[streak_8s_ease-in-out_infinite]" />
        <div className="absolute top-[40%] right-[5%] w-[400px] h-[1px] bg-gradient-to-r from-transparent via-green-400/15 to-transparent rotate-[-15deg] animate-[streak_12s_ease-in-out_2s_infinite]" />
        <div className="absolute bottom-[30%] left-[20%] w-[500px] h-[1px] bg-gradient-to-r from-transparent via-green-300/12 to-transparent rotate-[10deg] animate-[streak_10s_ease-in-out_4s_infinite]" />
      </div>

      <div className="relative z-10 max-w-5xl mx-auto animate-[fadeUp_1s_ease-out]">
        <div className="inline-flex items-center gap-2 px-4 py-1.5 mb-8 rounded-full border border-green-700/40 bg-green-900/20 backdrop-blur-sm">
          <div className="w-2 h-2 rounded-full bg-green-400 animate-pulse" />
          <span className="text-xs text-green-400 tracking-wide uppercase font-medium font-mono">
            AI-Powered Analytics
          </span>
        </div>

        <h1 className="text-5xl sm:text-6xl md:text-7xl lg:text-8xl font-[family-name:var(--font-heading)] font-bold text-white leading-[1.02] tracking-tight mb-4">
          Meet Sage
        </h1>
        <h1 className="text-5xl sm:text-6xl md:text-7xl lg:text-8xl font-[family-name:var(--font-heading)] font-bold leading-[1.02] tracking-tight mb-8">
          <span className="bg-gradient-to-r from-green-300 via-green-400 to-emerald-500 bg-clip-text text-transparent">
            Your Data Analyst
          </span>
        </h1>

        <p className="text-lg md:text-xl text-gray-400 max-w-2xl mx-auto leading-relaxed mb-12">
          Upload CSV, Excel, PowerPoint, or PDF. Sage autonomously analyzes,
          visualizes, and answers questions about your data in seconds.
        </p>

        <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
          <Link
            href="/app"
            className="group relative px-8 py-4 bg-green-500 hover:bg-green-400 text-black font-semibold rounded-full text-base transition-all duration-300 hover:shadow-[0_0_40px_rgba(34,197,94,0.4)] flex items-center gap-2"
          >
            Start Analyzing
            <svg className="w-4 h-4 transition-transform duration-200 group-hover:translate-x-1" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M13 7l5 5m0 0l-5 5m5-5H6" />
            </svg>
          </Link>
          <Link
            href="/app"
            className="px-8 py-4 border border-green-700/50 text-green-400 font-medium rounded-full text-base hover:bg-green-900/30 hover:border-green-600/50 transition-all duration-300"
          >
            Request Demo
          </Link>
        </div>
      </div>

      {/* Animated demo */}
      <div className="relative z-10 mt-16 w-full max-w-4xl mx-auto animate-[fadeUp_1s_ease-out_0.4s_both]">
        <AnimatedDemo />
        {/* Glow under demo */}
        <div className="absolute -bottom-10 left-1/2 -translate-x-1/2 w-3/4 h-20 bg-green-500/8 rounded-full blur-3xl" />
      </div>
    </section>
  );
}

/* ── Supported Formats ── */
function FormatsSection() {
  const formats = [
    { label: "CSV", desc: "Comma-separated values" },
    { label: "Excel", desc: "XLS & XLSX spreadsheets" },
    { label: "PowerPoint", desc: "PPTX presentations" },
    { label: "PDF", desc: "Document text extraction" },
  ];

  return (
    <section className="relative py-20 px-6 border-y border-green-800/20">
      <div className="max-w-5xl mx-auto">
        <div className="flex flex-col md:flex-row items-center justify-between gap-8">
          <div className="text-center md:text-left">
            <span className="text-xs tracking-[0.2em] uppercase text-green-500 font-mono mb-2 block">[ Supported Formats ]</span>
            <h3 className="text-2xl font-[family-name:var(--font-heading)] font-bold text-white">
              Works with your data
            </h3>
          </div>
          <div className="flex items-center gap-4 flex-wrap justify-center">
            {formats.map((f) => (
              <div
                key={f.label}
                className="flex items-center gap-3 px-5 py-3 rounded-xl border border-green-800/30 bg-green-900/15 hover:border-green-600/40 transition-colors"
              >
                <span className="text-sm font-bold text-green-400 font-mono">{f.label}</span>
                <span className="text-xs text-gray-500">{f.desc}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}

/* ── Features ── */
const features = [
  {
    bracket: "Autonomous Analysis",
    title: "Upload once, get everything.",
    titleRepeat: "Upload once, get everything.",
    desc: "A two-agent AI system writes and executes Python code autonomously — iterating through your data until every insight is found.",
    mockup: (
      <div className="bg-[#0c1f17]/70 rounded-xl border border-green-800/25 p-4 text-xs font-mono">
        <div className="text-green-600 mb-1"># Agent iteration 3/5</div>
        <div className="text-green-300/80">df.groupby(<span className="text-green-400">&apos;segment&apos;</span>).agg(&#123;</div>
        <div className="text-green-300/80 pl-4"><span className="text-green-400">&apos;revenue&apos;</span>: [<span className="text-green-400">&apos;sum&apos;</span>, <span className="text-green-400">&apos;mean&apos;</span>],</div>
        <div className="text-green-300/80 pl-4"><span className="text-green-400">&apos;growth&apos;</span>: <span className="text-green-400">&apos;mean&apos;</span></div>
        <div className="text-green-300/80">&#125;)</div>
        <div className="mt-2 text-gray-600">Output: 4 segments, 3 charts generated</div>
      </div>
    ),
  },
  {
    bracket: "Visualizations",
    title: "Charts that tell the story.",
    titleRepeat: "Charts that tell the story.",
    desc: "Auto-generated matplotlib and seaborn visualizations — bar charts, scatter plots, heatmaps, distributions — tailored to your data.",
    mockup: (
      <div className="bg-[#0c1f17]/70 rounded-xl border border-green-800/25 p-4">
        <div className="flex items-end gap-2 h-20">
          {[45, 62, 38, 78, 55, 88, 42, 95, 65, 72].map((h, i) => (
            <div key={i} className="flex-1 rounded-t bg-gradient-to-t from-green-600 to-green-400" style={{ height: `${h}%` }} />
          ))}
        </div>
        <div className="mt-3 flex gap-2">
          <span className="text-[10px] text-green-400 bg-green-900/40 px-2 py-0.5 rounded">Revenue by Region</span>
          <span className="text-[10px] text-green-400 bg-green-900/40 px-2 py-0.5 rounded">Auto-generated</span>
        </div>
      </div>
    ),
  },
  {
    bracket: "Natural Language Q&A",
    title: "Ask anything. Get answers.",
    titleRepeat: "Ask anything. Get answers.",
    desc: "Ask follow-up questions in plain English. Sage re-analyzes your data in real time with precise, data-backed responses.",
    mockup: (
      <div className="bg-[#0c1f17]/70 rounded-xl border border-green-800/25 p-4 space-y-3">
        <div className="flex gap-2 items-start">
          <div className="w-5 h-5 rounded-full bg-green-900/50 flex-shrink-0 mt-0.5" />
          <div className="text-xs text-gray-400 bg-green-950/50 rounded-lg px-3 py-2">What&apos;s the average order value by customer tier?</div>
        </div>
        <div className="flex gap-2 items-start">
          <div className="w-5 h-5 rounded-full bg-green-500/25 flex-shrink-0 mt-0.5" />
          <div className="text-xs text-green-200 bg-green-900/30 rounded-lg px-3 py-2">
            Enterprise: <span className="text-green-400 font-bold">$2,847</span> &middot;
            Pro: <span className="text-green-400 font-bold">$892</span> &middot;
            Starter: <span className="text-green-400 font-bold">$247</span>
          </div>
        </div>
      </div>
    ),
  },
];

function FeaturesSection() {
  return (
    <section id="features" className="relative py-32 px-6">
      <div className="max-w-6xl mx-auto">
        <SectionLabel>Features</SectionLabel>
        <h2 className="text-4xl md:text-5xl font-[family-name:var(--font-heading)] font-bold text-white tracking-tight text-center mb-4">
          Everything you need to
        </h2>
        <h2 className="text-4xl md:text-5xl font-[family-name:var(--font-heading)] font-bold tracking-tight text-center mb-20">
          <span className="text-green-400">understand your data</span>
        </h2>

        <div className="space-y-20">
          {features.map((feature, i) => (
            <div
              key={feature.bracket}
              className={`flex flex-col ${i % 2 === 1 ? "md:flex-row-reverse" : "md:flex-row"} items-center gap-10`}
            >
              {/* Text side */}
              <div className="flex-1">
                <span className="text-xs tracking-[0.2em] uppercase text-green-500 font-mono mb-4 block">
                  [ {feature.bracket} ]
                </span>
                <h3 className="text-3xl font-[family-name:var(--font-heading)] font-bold text-white mb-2 leading-tight">
                  {feature.title}
                </h3>
                <h3 className="text-3xl font-[family-name:var(--font-heading)] font-bold text-green-500/15 mb-6 leading-tight select-none" aria-hidden>
                  {feature.titleRepeat}
                </h3>
                <p className="text-base text-gray-400 leading-relaxed max-w-lg">
                  {feature.desc}
                </p>
                <a href="#" className="inline-flex items-center gap-1.5 text-sm text-green-400 hover:text-green-300 mt-6 group transition-colors">
                  Learn More
                  <svg className="w-3.5 h-3.5 transition-transform group-hover:translate-x-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M13 7l5 5m0 0l-5 5m5-5H6" />
                  </svg>
                </a>
              </div>

              {/* Mockup side */}
              <div className="flex-1 w-full">{feature.mockup}</div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

/* ── How It Works / Timeline ── */
function TimelineSection() {
  const steps = [
    { time: "Second 1", title: "Upload", desc: "Drag & drop any CSV, Excel, PPTX, or PDF file into the app." },
    { time: "Second 5", title: "Analyze", desc: "Sage writes & executes code autonomously to explore your data." },
    { time: "Second 30", title: "Insights", desc: "Get a full analysis with charts, statistics, and actionable findings." },
    { time: "Ongoing", title: "Ask", desc: "Ask follow-up questions in natural language. Get instant answers." },
  ];

  return (
    <section id="how-it-works" className="relative py-32 px-6">
      <div className="max-w-5xl mx-auto">
        <SectionLabel>How It Works</SectionLabel>
        <h2 className="text-4xl md:text-5xl font-[family-name:var(--font-heading)] font-bold text-white tracking-tight text-center mb-4">
          From upload to insight
        </h2>
        <h2 className="text-4xl md:text-5xl font-[family-name:var(--font-heading)] font-bold tracking-tight text-center mb-20">
          <span className="text-green-400">in under a minute</span>
        </h2>

        <div className="relative">
          {/* Timeline line */}
          <div className="absolute left-6 md:left-1/2 top-0 bottom-0 w-px bg-gradient-to-b from-green-700/50 via-green-600/25 to-green-800/10" />

          <div className="space-y-16">
            {steps.map((step, i) => (
              <div key={step.time} className={`relative flex flex-col md:flex-row items-start gap-8 ${i % 2 === 1 ? "md:flex-row-reverse" : ""}`}>
                {/* Dot */}
                <div className="absolute left-6 md:left-1/2 w-3 h-3 -translate-x-1/2 rounded-full bg-green-500 border-4 border-[#071210] z-10" />

                {/* Content card */}
                <div className={`flex-1 ml-14 md:ml-0 ${i % 2 === 0 ? "md:pr-16 md:text-right" : "md:pl-16"}`}>
                  <span className="inline-block text-xs font-mono text-green-400 bg-green-900/30 px-3 py-1 rounded-full mb-3">
                    {step.time}
                  </span>
                  <h3 className="text-2xl font-[family-name:var(--font-heading)] font-bold text-white mb-2">
                    {step.title}
                  </h3>
                  <p className="text-sm text-gray-500 max-w-sm leading-relaxed inline-block">
                    {step.desc}
                  </p>
                </div>

                {/* Spacer for other side */}
                <div className="flex-1 hidden md:block" />
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}

/* ── Security ── */
function SecuritySection() {
  return (
    <section id="security" className="relative py-32 px-6 border-t border-green-800/20">
      <div className="max-w-5xl mx-auto">
        <SectionLabel>Security</SectionLabel>
        <div className="flex flex-col md:flex-row items-center gap-12">
          <div className="flex-1">
            <h2 className="text-3xl md:text-4xl font-[family-name:var(--font-heading)] font-bold text-white tracking-tight mb-6">
              Sandboxed execution.
              <br />
              <span className="text-green-400">Your data stays safe.</span>
            </h2>
            <p className="text-base text-gray-400 leading-relaxed mb-8">
              All AI-generated code runs in an isolated Google Colab environment with restricted imports,
              execution timeouts, and no network access. Your data never leaves the analysis pipeline.
            </p>
            <div className="flex flex-wrap gap-3">
              {["Sandboxed Runtime", "No Network Access", "Execution Timeouts", "Import Restrictions"].map((item) => (
                <span key={item} className="text-xs font-mono text-green-400 bg-green-900/25 border border-green-800/25 px-3 py-1.5 rounded-lg">
                  {item}
                </span>
              ))}
            </div>
          </div>

          {/* Architecture diagram mockup */}
          <div className="flex-1">
            <div className="bg-[#0c1f17]/70 rounded-2xl border border-green-800/25 p-6">
              <div className="grid grid-cols-3 gap-3">
                {[
                  { label: "Upload", icon: "M3 16.5v2.25A2.25 2.25 0 005.25 21h13.5A2.25 2.25 0 0021 18.75V16.5m-13.5-9L12 3m0 0l4.5 4.5M12 3v13.5" },
                  { label: "Parse", icon: "M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m2.25 0H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z" },
                  { label: "Analyze", icon: "M9.813 15.904L9 18.75l-.813-2.846a4.5 4.5 0 00-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 003.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 003.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 00-3.09 3.09z" },
                ].map((item) => (
                  <div key={item.label} className="flex flex-col items-center gap-2 p-3 rounded-xl bg-green-900/20 border border-green-800/20">
                    <svg className="w-5 h-5 text-green-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                      <path strokeLinecap="round" strokeLinejoin="round" d={item.icon} />
                    </svg>
                    <span className="text-[10px] text-green-400 font-mono">{item.label}</span>
                  </div>
                ))}
              </div>
              <div className="flex items-center justify-center my-3">
                <svg className="w-4 h-4 text-green-700" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                  <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 13.5L12 21m0 0l-7.5-7.5M12 21V3" />
                </svg>
              </div>
              <div className="rounded-xl border-2 border-dashed border-green-700/30 p-4 text-center">
                <div className="flex items-center justify-center gap-2 mb-1">
                  <svg className="w-4 h-4 text-green-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                    <path strokeLinecap="round" strokeLinejoin="round" d="M9 12.75L11.25 15 15 9.75m-3-7.036A11.959 11.959 0 013.598 6 11.99 11.99 0 003 9.749c0 5.592 3.824 10.29 9 11.623 5.176-1.332 9-6.03 9-11.622 0-1.31-.21-2.571-.598-3.751h-.152c-3.196 0-6.1-1.248-8.25-3.285z" />
                  </svg>
                  <span className="text-xs font-mono text-green-400">Sandboxed Colab Runtime</span>
                </div>
                <span className="text-[10px] text-green-700">Isolated execution environment</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

/* ── CTA ── */
function CTASection() {
  return (
    <section className="relative py-32 px-6 overflow-hidden">
      <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
        <div className="w-[600px] h-[600px] bg-green-500/5 rounded-full blur-[120px]" />
      </div>

      {/* SVG flowing lines */}
      <svg className="absolute inset-0 w-full h-full opacity-[0.04]" viewBox="0 0 1200 500" fill="none" preserveAspectRatio="none">
        <path d="M0 250 Q300 100 600 250 T1200 250" stroke="currentColor" strokeWidth="2" className="text-green-400" />
        <path d="M0 280 Q300 130 600 280 T1200 280" stroke="currentColor" strokeWidth="1" className="text-green-400" />
        <path d="M0 220 Q300 70 600 220 T1200 220" stroke="currentColor" strokeWidth="1.5" className="text-green-400" />
      </svg>

      <div className="relative z-10 max-w-3xl mx-auto text-center">
        <SectionLabel>Get Started</SectionLabel>
        <h2 className="text-4xl md:text-5xl font-[family-name:var(--font-heading)] font-bold text-white tracking-tight mb-4">
          Ready to transform
        </h2>
        <h2 className="text-4xl md:text-5xl font-[family-name:var(--font-heading)] font-bold tracking-tight mb-8">
          <span className="text-green-400">your data workflow?</span>
        </h2>
        <p className="text-lg text-gray-400 mb-10">
          Stop wrestling with spreadsheets. Let Sage do the heavy lifting.
        </p>
        <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
          <Link
            href="/app"
            className="group inline-flex items-center gap-2 px-10 py-4 bg-green-500 hover:bg-green-400 text-black font-semibold rounded-full text-base transition-all duration-300 hover:shadow-[0_0_40px_rgba(34,197,94,0.4)]"
          >
            Get Started Free
            <svg className="w-4 h-4 transition-transform duration-200 group-hover:translate-x-1" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M13 7l5 5m0 0l-5 5m5-5H6" />
            </svg>
          </Link>
          <Link
            href="/app"
            className="px-10 py-4 border border-green-700/50 text-green-400 font-medium rounded-full text-base hover:bg-green-900/30 hover:border-green-600/50 transition-all duration-300"
          >
            Request Demo
          </Link>
        </div>
      </div>
    </section>
  );
}

/* ── Footer ── */
function Footer() {
  return (
    <footer className="border-t border-green-800/20 py-16 px-8 relative overflow-hidden">
      {/* SVG background art */}
      <svg className="absolute inset-0 w-full h-full opacity-[0.03]" viewBox="0 0 1200 300" fill="none" preserveAspectRatio="none">
        <path d="M0 150 Q200 50 400 150 T800 150 T1200 150" stroke="currentColor" strokeWidth="2" className="text-green-400" />
        <path d="M0 180 Q200 80 400 180 T800 180 T1200 180" stroke="currentColor" strokeWidth="1" className="text-green-400" />
      </svg>

      <div className="max-w-6xl mx-auto relative z-10">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-8 mb-12">
          <div>
            <h4 className="text-xs font-mono text-green-500 uppercase tracking-wider mb-4">Product</h4>
            <ul className="space-y-2">
              <li><Link href="/app" className="text-sm text-gray-500 hover:text-white transition-colors">App</Link></li>
              <li><a href="#features" className="text-sm text-gray-500 hover:text-white transition-colors">Features</a></li>
              <li><a href="#security" className="text-sm text-gray-500 hover:text-white transition-colors">Security</a></li>
            </ul>
          </div>
          <div>
            <h4 className="text-xs font-mono text-green-500 uppercase tracking-wider mb-4">Formats</h4>
            <ul className="space-y-2">
              <li><span className="text-sm text-gray-500">CSV</span></li>
              <li><span className="text-sm text-gray-500">Excel (XLSX)</span></li>
              <li><span className="text-sm text-gray-500">PowerPoint</span></li>
              <li><span className="text-sm text-gray-500">PDF</span></li>
            </ul>
          </div>
          <div>
            <h4 className="text-xs font-mono text-green-500 uppercase tracking-wider mb-4">Resources</h4>
            <ul className="space-y-2">
              <li><a href="https://github.com/ashcastelinocs124/ai-data-analyst" target="_blank" rel="noopener noreferrer" className="text-sm text-gray-500 hover:text-white transition-colors">GitHub</a></li>
              <li><a href="#how-it-works" className="text-sm text-gray-500 hover:text-white transition-colors">Documentation</a></li>
            </ul>
          </div>
          <div>
            <h4 className="text-xs font-mono text-green-500 uppercase tracking-wider mb-4">Company</h4>
            <ul className="space-y-2">
              <li><span className="text-sm text-gray-500">Open Source</span></li>
              <li><span className="text-sm text-gray-500">MIT License</span></li>
            </ul>
          </div>
        </div>

        <div className="flex flex-col sm:flex-row items-center justify-between gap-4 pt-8 border-t border-green-800/20">
          <div className="flex items-center gap-2.5">
            <div className="w-6 h-6 rounded bg-gradient-to-br from-green-400 to-emerald-600 flex items-center justify-center">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
                <path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z" />
              </svg>
            </div>
            <span className="text-sm text-gray-500">Sage</span>
          </div>
          <span className="text-xs text-gray-600">&copy; 2026 &middot; Built with Next.js, FastAPI, and OpenAI</span>
        </div>
      </div>
    </footer>
  );
}

/* ── Page ── */
export default function LandingPage() {
  return (
    <div className="min-h-screen bg-[#071210] text-white overflow-x-hidden">
      <Navbar />
      <HeroSection />
      <FormatsSection />
      <FeaturesSection />
      <TimelineSection />
      <SecuritySection />
      <CTASection />
      <Footer />
    </div>
  );
}
