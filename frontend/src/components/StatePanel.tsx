import type { ReactNode } from "react";

interface StatePanelProps {
  loading: boolean;
  error: string | null;
  onRetry?: () => void;
  loadingLabel?: string;
  children: ReactNode;
}

export function StatePanel({
  loading,
  error,
  onRetry,
  loadingLabel = "Loading synthetic demo data...",
  children,
}: StatePanelProps) {
  if (loading) {
    return (
      <div className="state-box state-loading" role="status" aria-live="polite">
        <span className="spinner" aria-hidden="true" />
        <span>{loadingLabel}</span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="state-box state-error" role="alert">
        <div>
          <strong>API request failed:</strong> {error}
        </div>
        {onRetry ? (
          <button type="button" className="btn-secondary" onClick={onRetry}>
            Retry
          </button>
        ) : null}
      </div>
    );
  }

  return <>{children}</>;
}
