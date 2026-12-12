import { PUBLIC_INSPECTION_SAMPLES } from "../data/publicInspectionSamples";

const CLASS_COLORS: Record<number, string> = {
  0: "#f5a623",
  1: "#168baf",
  2: "#d85d64",
};

export function InspectionView() {
  const defectClassCount = new Set(PUBLIC_INSPECTION_SAMPLES.map((sample) => sample.defectClass)).size;

  return (
    <div className="view-stack inspection-gallery">
      <section className="card inspection-intro">
        <div className="card-header">
          <div>
            <span className="eyebrow">PUBLIC RESEARCH PHOTOS</span>
            <h2>Real track inspection samples</h2>
            <p className="card-subtitle">
              Browse actual railway-track images with the defect boxes supplied in the dataset.
            </p>
          </div>
          <span className="badge badge-public">6 labelled photos</span>
        </div>
        <div className="inspection-stats">
          <div><strong>{PUBLIC_INSPECTION_SAMPLES.length}</strong><span>held-out sample photos</span></div>
          <div><strong>{defectClassCount}</strong><span>reference defect classes</span></div>
          <div><strong>{PUBLIC_INSPECTION_SAMPLES.length}</strong><span>dataset annotation boxes</span></div>
        </div>
        <p className="inspection-honesty-note">
          The boxes are original dataset annotations, not predictions from a RAILMIND AI model.
          The image source is a public research dataset; these photos are not verified as Indian
          Railways locations and cannot guide real maintenance decisions.
        </p>
      </section>

      <div className="inspection-sample-grid">
        {PUBLIC_INSPECTION_SAMPLES.map((sample, index) => {
          const boxX = sample.centerX - sample.width / 2;
          const boxY = sample.centerY - sample.height / 2;
          const color = CLASS_COLORS[sample.classId];

          return (
            <article className="card inspection-sample-card" key={sample.id}>
              <div className="inspection-photo-frame">
                <img src={sample.image} alt={`Public railway track sample with a dataset-labelled ${sample.defectClass.toLowerCase()}`} loading="lazy" />
                <svg
                  className="inspection-annotation-layer"
                  viewBox="0 0 1 1"
                  preserveAspectRatio="none"
                  role="img"
                  aria-label={`Dataset annotation box for ${sample.defectClass}`}
                >
                  <rect
                    x={boxX}
                    y={boxY}
                    width={sample.width}
                    height={sample.height}
                    fill={`${color}30`}
                    stroke={color}
                    strokeWidth={0.006}
                    vectorEffect="non-scaling-stroke"
                  />
                </svg>
                <span className="inspection-reference-badge">Reference label</span>
              </div>
              <div className="inspection-sample-copy">
                <div className="inspection-sample-heading">
                  <h3>{sample.defectClass}</h3>
                  <span style={{ color }}>
                    Sample {String(index + 1).padStart(2, "0")}
                  </span>
                </div>
                <p>One source annotation · held-out test split</p>
                <details className="inspection-provenance">
                  <summary>View sample details</summary>
                  <dl>
                    <div><dt>Dataset label</dt><dd>{sample.defectClass} (class {sample.classId})</dd></div>
                    <div><dt>Source file</dt><dd>{sample.originalFile}</dd></div>
                    <div><dt>Box centre</dt><dd>{sample.centerX.toFixed(3)}, {sample.centerY.toFixed(3)}</dd></div>
                    <div><dt>Box size</dt><dd>{sample.width.toFixed(3)} × {sample.height.toFixed(3)} of image</dd></div>
                  </dl>
                </details>
              </div>
            </article>
          );
        })}
      </div>

      <section className="card inspection-attribution">
        <h3>Dataset credit and scope</h3>
        <p>
          Samples are adapted from the RSD-YOLO rail-surface-defect dataset, which its maintainers
          describe as reorganized from public Roboflow imagery. The dataset metadata reports a
          Creative Commons Attribution 4.0 licence; this app includes six test-split image/label
          pairs and preserves their supplied labels.
        </p>
        <p>
          <a href="https://github.com/camellia6497/RSD-YOLO-Dataset" target="_blank" rel="noreferrer">Dataset and attribution ↗</a>
          <span aria-hidden="true"> · </span>
          <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noreferrer">CC BY 4.0 ↗</a>
        </p>
      </section>
    </div>
  );
}
