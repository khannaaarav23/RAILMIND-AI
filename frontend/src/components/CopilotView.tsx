import { type FormEvent, useState } from "react";

import { askCopilotDemo } from "../api/client";
import type { CopilotDemoResponse } from "../types/api";
import { formatLabel } from "../utils/format";

const PRESET_QUESTIONS = [
  "How did the modeled delay to train 20171 affect train 20172?",
  "Tell me about train 11058",
  "What trains stop at Agra Cantt.?",
  "Show Gwalior Junction station details",
  "How many stations and trains are in this network?",
  "What are the timetable snapshot dates and sources?",
  "What happens if SEG-RKMP-VGLJ is blocked?",
  "Which service is most delayed?",
  "What is the weather today?",
];

export function CopilotView() {
  const [question, setQuestion] = useState(PRESET_QUESTIONS[0]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<CopilotDemoResponse | null>(null);

  async function submitQuestion(text: string) {
    const trimmed = text.trim();
    if (trimmed.length < 3 || trimmed.length > 200) {
      setError("Question must be between 3 and 200 characters.");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const response = await askCopilotDemo(trimmed);
      setResult(response);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to query the demo copilot.");
    } finally {
      setLoading(false);
    }
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    void submitQuestion(question);
  }

  function handlePreset(preset: string) {
    setQuestion(preset);
    void submitQuestion(preset);
  }

  return (
    <div className="view-stack">
      <section className="card">
        <div className="card-header">
          <div>
            <h2>Bounded Read-Only Copilot</h2>
            <p className="card-subtitle">
              Ask about public station and service records, timetable provenance, or modeled
              simulation outcomes. Answers use bounded rule matching with evidence; no external
              LLM, arbitrary database query, or live railway feed is used.
            </p>
          </div>
          <span className="badge badge-synthetic">Read-Only Prototype</span>
        </div>

        <form className="copilot-form" onSubmit={handleSubmit}>
          <label className="sr-only" htmlFor="copilot-question-input">
            Ask about a public timetable station, train, or modeled simulation
          </label>
          <input
            id="copilot-question-input"
            type="text"
            value={question}
            minLength={3}
            maxLength={200}
            placeholder="Try a station name/code, train number, source question, or what-if scenario..."
            onChange={(e) => setQuestion(e.target.value)}
          />
          <button type="submit" className="btn-primary" disabled={loading}>
            {loading ? "Checking..." : "Ask Copilot"}
          </button>
        </form>

        <div className="copilot-meta-row">
          <span className="char-counter">{question.trim().length}/200 characters</span>
          <div className="preset-list" aria-label="Sample questions">
            {PRESET_QUESTIONS.map((preset) => (
              <button
                key={preset}
                type="button"
                className="chip-button"
                disabled={loading}
                onClick={() => handlePreset(preset)}
              >
                {preset}
              </button>
            ))}
          </div>
        </div>

        {error ? (
          <div className="state-box state-error" role="alert">
            <span>{error}</span>
          </div>
        ) : null}

        {loading && !result ? (
          <div className="state-box state-loading" role="status">
            <span className="spinner" aria-hidden="true" />
            <span>Querying bounded copilot...</span>
          </div>
        ) : null}

        {result ? (
          <div className="copilot-result" aria-live="polite">
            <div className="copilot-result-header">
              <span className={result.answered ? "badge badge-ok" : "badge badge-warn"}>
                {result.answered ? "Answered from synthetic runs" : "Unsupported (answered=false)"}
              </span>
              <span className="badge badge-neutral">Intent: {formatLabel(result.intent)}</span>
            </div>

            <p className="copilot-answer">{result.answer}</p>

            <div className="two-col-grid">
              <div className="subpanel">
                <h4>Supporting Evidence</h4>
                {result.evidence.length > 0 ? (
                  <ul className="plain-list">
                    {result.evidence.map((item) => (
                      <li key={item}>{item}</li>
                    ))}
                  </ul>
                ) : (
                  <p className="muted-note">
                    No evidence returned because the question is outside the supported synthetic
                    scope.
                  </p>
                )}
              </div>

              <div className="subpanel">
                <h4>Scope & Limitations</h4>
                <p className="scope-line">
                  <strong>Data scope:</strong> {result.data_scope}
                </p>
                <ul className="plain-list">
                  {result.limitations.map((limit) => (
                    <li key={limit}>{limit}</li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
        ) : (
          <p className="muted-note">
            Choose a sample question above or type your own (3–200 characters) to verify grounded
            answers and unsupported-question handling.
          </p>
        )}
      </section>
    </div>
  );
}
