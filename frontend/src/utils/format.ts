/**
 * Format minute-of-day to the nearest displayed minute.
 */
export function formatMinuteOfDay(minute: number): string {
  const safe = Math.max(0, Math.round(minute));
  const wholeMinutes = safe;
  const hours = Math.floor(wholeMinutes / 60) % 24;
  const mins = wholeMinutes % 60;
  const hh = String(hours).padStart(2, "0");
  const mm = String(mins).padStart(2, "0");
  return `${hh}:${mm}`;
}

export function formatScheduleMinute(minute: number): string {
  const dayOffset = Math.floor(Math.max(0, minute) / 1440);
  return `${formatMinuteOfDay(minute)}${dayOffset ? ` (+${dayOffset} day)` : ""}`;
}

export function formatSignedMinutes(value: number): string {
  const prefix = value > 0 ? "+" : "";
  return `${prefix}${value.toFixed(2)} min`;
}

export function formatLabel(raw: string): string {
  return raw.replace(/_/g, " ");
}

const TRAIN_NAMES: Record<string, string> = {
  "20171": "Rani Kamalapati–Hazrat Nizamuddin Vande Bharat Express",
  "20172": "Hazrat Nizamuddin–Rani Kamalapati Vande Bharat Express",
};

const STATION_NAMES: Record<string, string> = {
  NZM: "Hazrat Nizamuddin",
  AGC: "Agra Cantt.",
  GWL: "Gwalior Junction",
  VGLJ: "Virangana Lakshmibai Jhansi Junction",
  RKMP: "Rani Kamalapati",
};

export function formatTrain(code: string, services?: readonly { code: string; name: string }[]): string {
  const name = services?.find((service) => service.code === code)?.name ?? TRAIN_NAMES[code];
  return name ? `${code} · ${name}` : code;
}

export function formatRoute(codes: string[], stations?: readonly { code: string; name: string }[]): string {
  return codes.map((code) => stations?.find((station) => station.code === code)?.name ?? STATION_NAMES[code] ?? code).join(" → ");
}

export function formatRouteSummary(codes: string[], stations?: readonly { code: string; name: string }[]): string {
  if (codes.length === 0) return "Route unavailable";
  const nameFor = (code: string) => stations?.find((station) => station.code === code)?.name ?? STATION_NAMES[code] ?? code;
  return `${nameFor(codes[0])} → ${nameFor(codes[codes.length - 1])}`;
}
