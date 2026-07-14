"use client";

import { FormEvent, useState } from "react";

type GeneratedContent = {
  hooks: string[];
  caption: string;
  videoScript: string;
  engagementPrompts: string[];
};

export default function HomePage() {
  const [topic, setTopic] = useState("What to wear to a spring brunch");
  const [platform, setPlatform] = useState("Instagram");
  const [generated, setGenerated] = useState<GeneratedContent | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
      const response = await fetch(`${apiUrl}/content/generate`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ topic, platform }),
      });

      if (!response.ok) {
        throw new Error("The content generator was unable to create a draft.");
      }

      const data = (await response.json()) as GeneratedContent;
      setGenerated(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "An unknown error occurred.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="page-shell">
      <section className="dashboard-card">
        <div className="dashboard-header">
          <div>
            <span className="eyebrow">StylePilot AI</span>
            <h1>Creator workspace</h1>
          </div>
          <button className="primary-button" type="button">
            New draft
          </button>
        </div>

        <div className="stats-row">
          <div className="stat-card">
            <span>Pending review</span>
            <strong>12</strong>
          </div>
          <div className="stat-card">
            <span>Approved today</span>
            <strong>4</strong>
          </div>
          <div className="stat-card">
            <span>Avg engagement</span>
            <strong>6.8%</strong>
          </div>
        </div>

        <form className="content-form" onSubmit={handleSubmit}>
          <label>
            <span>Content topic</span>
            <input
              value={topic}
              onChange={(event) => setTopic(event.target.value)}
              placeholder="e.g. Outfit ideas for a summer wedding"
            />
          </label>

          <label>
            <span>Platform</span>
            <select value={platform} onChange={(event) => setPlatform(event.target.value)}>
              <option value="Instagram">Instagram</option>
              <option value="TikTok">TikTok</option>
              <option value="Reels">Reels</option>
            </select>
          </label>

          <button className="submit-button" type="submit" disabled={loading}>
            {loading ? "Generating..." : "Generate draft"}
          </button>
        </form>

        {error ? <p className="error-text">{error}</p> : null}

        {generated ? (
          <section className="result-panel">
            <div>
              <h2>Hooks</h2>
              <ol>
                {generated.hooks.map((hook) => (
                  <li key={hook}>{hook}</li>
                ))}
              </ol>
            </div>

            <div>
              <h2>Caption</h2>
              <p>{generated.caption}</p>
            </div>

            <div>
              <h2>Video script</h2>
              <p>{generated.videoScript}</p>
            </div>

            <div>
              <h2>Engagement prompts</h2>
              <ul>
                {generated.engagementPrompts.map((prompt) => (
                  <li key={prompt}>{prompt}</li>
                ))}
              </ul>
            </div>
          </section>
        ) : null}
      </section>
    </main>
  );
}
