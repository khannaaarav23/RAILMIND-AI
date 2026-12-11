import type { InspectionDemoResponse } from "../types/api";
import { formatLabel } from "../utils/format";

interface InspectionViewProps {
  inspection: InspectionDemoResponse;
}

export function InspectionView({ inspection }: InspectionViewProps) {
  return (
    <div className="view-stack">
      <div className="notice-banner" role="note">
        <strong>Metadata-only synthetic inspection:</strong>{" "}
        <code>GET /api/v1/inspection/demo</code> returns generated sample provenance, heuristic
        scores, and bounding-box coordinates — not pixel image files. Coordinate diagrams below plot
        only the returned bounding-box geometry over the declared frame size.
      </div>

      <div className="two-col-grid">
        {inspection.samples.map((sample) => (
          <section className="card" key={sample.sample_id}>
            <div className="card-header">
              <div>
                <h3>{sample.sample_id}</h3>
                <p className="card-subtitle">
                  Source: <code>{sample.source_reference}</code>
                </p>
              </div>
              <span
                className={
                  sample.findings.length > 0 ? "badge badge-warn" : "badge badge-ok"
                }
              >
                {formatLabel(sample.expected_label)}
              </span>
            </div>

            <div className="inspection-layout">
              <div className="bbox-diagram-wrap">
                <svg
                  className="bbox-svg"
                  viewBox={`0 0 ${sample.image_width} ${sample.image_height}`}
                  role="img"
                  aria-label={`Bounding-box coordinate geometry for ${sample.sample_id}`}
                >
                  <rect
                    x={0}
                    y={0}
                    width={sample.image_width}
                    height={sample.image_height}
                    fill="#f8fafc"
                    stroke="#cbd5e1"
                    strokeWidth={1.5}
                  />
                  {[0.25, 0.5, 0.75].map((ratio) => (
                    <g key={ratio} stroke="#e2e8f0" strokeWidth={0.75} strokeDasharray="3 3">
                      <line
                        x1={sample.image_width * ratio}
                        y1={0}
                        x2={sample.image_width * ratio}
                        y2={sample.image_height}
                      />
                      <line
                        x1={0}
                        y1={sample.image_height * ratio}
                        x2={sample.image_width}
                        y2={sample.image_height * ratio}
                      />
                    </g>
                  ))}
                  {sample.findings.map((finding, idx) => (
                    <rect
                      key={`${finding.category}-${idx}`}
                      x={finding.bounding_box.x}
                      y={finding.bounding_box.y}
                      width={Math.max(2, finding.bounding_box.width)}
                      height={Math.max(2, finding.bounding_box.height)}
                      fill="rgba(217, 119, 6, 0.28)"
                      stroke="#b45309"
                      strokeWidth={1.5}
                    />
                  ))}
                </svg>
                <span className="bbox-caption">
                  {sample.image_width} × {sample.image_height} px coordinate frame (metadata only)
                </span>
              </div>

              <div className="inspection-meta">
                <dl className="detail-list">
                  <div>
                    <dt>Source Type</dt>
                    <dd>{sample.source_type}</dd>
                  </div>
                  <div>
                    <dt>Detector</dt>
                    <dd>
                      <code>{sample.detector_id}</code>
                    </dd>
                  </div>
                  <div>
                    <dt>Dimensions</dt>
                    <dd>
                      {sample.image_width} × {sample.image_height}
                    </dd>
                  </div>
                  <div>
                    <dt>Findings Count</dt>
                    <dd>{sample.findings.length}</dd>
                  </div>
                </dl>

                {sample.findings.length === 0 ? (
                  <p className="muted-note">No candidate findings reported for this clear sample.</p>
                ) : (
                  <ul className="finding-list">
                    {sample.findings.map((finding, idx) => (
                      <li key={`${finding.category}-${idx}`}>
                        <strong>{formatLabel(finding.category)}</strong> — heuristic score{" "}
                        <code>{finding.heuristic_score.toFixed(2)}</code> at box (x=
                        {finding.bounding_box.x}, y={finding.bounding_box.y}, w=
                        {finding.bounding_box.width}, h={finding.bounding_box.height})
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            </div>

            <div className="sample-limits">
              <strong>Sample limitations</strong>
              <ul className="plain-list">
                {sample.limitations.map((limit) => (
                  <li key={limit}>{limit}</li>
                ))}
              </ul>
            </div>
          </section>
        ))}
      </div>

      <section className="card card-muted">
        <h3>Overall Inspection Limitations</h3>
        <ul className="plain-list">
          {inspection.overall_limitations.map((limit) => (
            <li key={limit}>{limit}</li>
          ))}
        </ul>
      </section>
    </div>
  );
}
