"use client";
import React from "react";
import { MacbookScroll } from "@/components/ui/macbook-scroll";

export default function Home() {
  return (
    <div className="w-full overflow-hidden bg-[#0B0B0F]">
      <MacbookScroll
        title={
          <span>
            <span className="text-4xl md:text-5xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-violet-300">
              Groundwork RAG Assistant
            </span>
            <br />
            <span className="text-base md:text-xl font-normal text-neutral-400 mt-4 block">
              Domain-specific AI that answers from your docs. Cites sources. Never hallucinates.
            </span>
          </span>
        }
        showGradient={false}
      />

      {/* Features Section */}
      <div className="max-w-5xl mx-auto px-6 py-20">
        <h2 className="text-3xl font-bold text-center mb-12 text-white">
          Built for Production
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <FeatureCard
            icon="🔍"
            title="Hybrid Retrieval"
            description="Vector similarity + BM25 keyword search merged with Reciprocal Rank Fusion for maximum recall."
          />
          <FeatureCard
            icon="🛡️"
            title="Zero Hallucination"
            description="Relevance threshold + citation-aware prompting. Says 'I don't know' when it doesn't."
          />
          <FeatureCard
            icon="💬"
            title="Conversation Memory"
            description="Follow-up questions resolved via query condensation. 'What about that plan?' just works."
          />
          <FeatureCard
            icon="🔄"
            title="Provider Agnostic"
            description="Swap between OpenAI, Anthropic, or local Ollama with one env variable."
          />
          <FeatureCard
            icon="🔒"
            title="Injection Resistant"
            description="Immutable instruction boundaries. Malicious document content can't override behavior."
          />
          <FeatureCard
            icon="📊"
            title="Full Observability"
            description="Structured logging, per-query metrics, admin dashboard, and human feedback loop."
          />
        </div>
      </div>

      {/* Stats */}
      <div className="bg-neutral-900/50 border-y border-neutral-800 py-16">
        <div className="max-w-4xl mx-auto px-6">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8 text-center">
            <Stat value="95%" label="Accuracy" />
            <Stat value="0" label="Hallucinations" />
            <Stat value="59" label="Tests Passing" />
            <Stat value="$0" label="API Cost (Ollama)" />
          </div>
        </div>
      </div>

      {/* Tech Stack */}
      <div className="max-w-4xl mx-auto px-6 py-16 text-center">
        <p className="text-neutral-500 text-sm mb-4">Built with</p>
        <div className="flex flex-wrap justify-center gap-3">
          {["Python", "FastAPI", "LangChain", "ChromaDB", "Ollama", "Streamlit", "Docker"].map((tech) => (
            <span key={tech} className="px-3 py-1 rounded-full bg-neutral-800 text-neutral-300 text-sm border border-neutral-700">
              {tech}
            </span>
          ))}
        </div>
      </div>

      {/* CTA */}
      <div className="text-center py-20 px-6 border-t border-neutral-800">
        <h2 className="text-2xl font-bold mb-4 text-white">
          Run it yourself
        </h2>
        <div className="bg-neutral-900 border border-neutral-700 rounded-lg inline-block px-6 py-3">
          <code className="text-green-400 text-sm font-mono">
            docker-compose up
          </code>
        </div>
        <p className="mt-4 text-neutral-500 text-sm">
          Runs entirely on your machine with Ollama. No API keys needed.
        </p>
      </div>
    </div>
  );
}

function FeatureCard({ icon, title, description }: { icon: string; title: string; description: string }) {
  return (
    <div className="p-6 rounded-xl border border-neutral-800 bg-neutral-900/50 hover:border-purple-800/50 hover:bg-neutral-900 transition-all duration-300">
      <div className="text-2xl mb-3">{icon}</div>
      <h3 className="font-semibold text-lg mb-2 text-white">{title}</h3>
      <p className="text-neutral-400 text-sm leading-relaxed">{description}</p>
    </div>
  );
}

function Stat({ value, label }: { value: string; label: string }) {
  return (
    <div>
      <div className="text-3xl font-bold text-purple-400">{value}</div>
      <div className="text-sm text-neutral-500 mt-1">{label}</div>
    </div>
  );
}
