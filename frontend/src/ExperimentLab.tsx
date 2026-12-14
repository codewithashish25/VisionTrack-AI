import { useEffect, useState } from "react";
import { ApiError, getExperiments } from "./api";
import type { ExperimentInfo } from "./types";

function formatMetric(value: number): string {
  return `${(value * 100).toFixed(1)}%`;
}

export default function ExperimentLab() {
  const [experiments, setExperiments] = useState<ExperimentInfo[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    getExperiments()
      .then((registry) => {
        if (active) setExperiments(registry.experiments);
      })
      .catch((requestError: unknown) => {
        if (!active) return;
        setError(requestError instanceof ApiError ? requestError.message : "Could not load evaluation results.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => { active = false; };
  }, []);

  return (
    <>
      <section className="intro video-intro">
        <div className="eyebrow"><span>03</span> / EVALUATION</div>
        <h1>Measure what<br /><em>the model sees.</em></h1>
        <p>Review held-out detection results and class-level performance from the configured model card.</p>
      </section>

      {loading ? <p className="experiment-message" role="status">Loading experiment results…</p>
        : error ? <p className="error-message" role="alert">{error}</p>
          : experiments.length === 0 ? (
            <section className="experiment-empty" aria-live="polite">
              <span className="section-kicker">NO EVALUATION AVAILABLE</span>
              <p>Add a valid <code>model_card.json</code> under <code>experiments/reports/&lt;run&gt;/</code> or beside the configured checkpoint.</p>
            </section>
          ) : experiments.map((experiment) => (
            <article className="experiment-card" key={experiment.model_id}>
              <header className="experiment-header">
                <div><span className="section-kicker">{experiment.experiment_id} · {experiment.dataset.toUpperCase()}</span><h2>{experiment.name.replaceAll("_", " ")}</h2></div>
                <span className="experiment-model">{experiment.model_id}</span>
              </header>
              <p className="experiment-context">Held-out evaluation · {experiment.evaluation_split} · {experiment.test_images.toLocaleString()} images</p>

              <div className="experiment-metrics">
                <div><span>mAP50</span><strong>{formatMetric(experiment.map50)}</strong></div>
                <div><span>mAP50–95</span><strong>{formatMetric(experiment.map50_95)}</strong></div>
                <div><span>PRECISION</span><strong>{formatMetric(experiment.precision)}</strong></div>
                <div><span>RECALL</span><strong>{formatMetric(experiment.recall)}</strong></div>
                <div><span>F1</span><strong>{formatMetric(experiment.f1)}</strong></div>
                <div><span>CONFIDENCE</span><strong>{formatMetric(experiment.confidence)}</strong></div>
              </div>

              <div className="class-results">
                <h3>Per-class results</h3>
                <div className="class-results-head"><span>CLASS</span><span>PRECISION</span><span>RECALL</span><span>F1</span></div>
                {experiment.per_class.map((item) => (
                  <div className="class-results-row" key={item.class_name}>
                    <strong>{item.class_name}</strong><span>{formatMetric(item.precision)}</span><span>{formatMetric(item.recall)}</span><span>{formatMetric(item.f1)}</span>
                  </div>
                ))}
              </div>

              {experiment.known_limitations.length > 0 && (
                <aside className="experiment-limitations"><span className="section-kicker">KNOWN LIMITATIONS</span><ul>{experiment.known_limitations.map((limitation) => <li key={limitation}>{limitation}</li>)}</ul></aside>
              )}
            </article>
          ))}
    </>
  );
}
