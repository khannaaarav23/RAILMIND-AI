/**
 * Format minute-of-day (e.g. 480 -> "08:00", 507.79 -> "08:27.79").
 */
export function formatMinuteOfDay(minute: number): string {
  const safe = Math.max(0, minute);
  const wholeMinutes = Math.floor(safe);
  const hours = Math.floor(wholeMinutes / 60) % 24;
  const mins = wholeMinutes % 60;
  const fraction = safe - wholeMinutes;
  const hh = String(hours).padStart(2, "0");
  const mm = String(mins).padStart(2, "0");
  if (fraction >= 0.005) {
    const fracStr = fraction.toFixed(2).slice(1); // ".79"
    return `${hh}:${mm}${fracStr}`;
  }
  return `${hh}:${mm}`;
}

export function formatSignedMinutes(value: number): string {
  const prefix = value > 0 ? "+" : "";
  return `${prefix}${value.toFixed(2)} min`;
}

export function formatLabel(raw: string): string {
  return raw.replace(/_/g, " ");
}
