export interface StationResponse {
  code: string;
  name: string;
}

export interface TrackSegmentResponse {
  code: string;
  from_station_code: string;
  to_station_code: string;
  distance_km: number;
  max_speed_kph: number;
  track_count: number;
  bidirectional: boolean;
}

export interface TrainServiceResponse {
  code: string;
  origin_station_code: string;
  destination_station_code: string;
  scheduled_departure_minute: number;
  scheduled_arrival_minute: number;
  is_active: boolean;
}

export interface NetworkResponse {
  stations: StationResponse[];
  track_segments: TrackSegmentResponse[];
  train_services: TrainServiceResponse[];
}

export type SimulationEventType =
  | "departure_delay"
  | "departure"
  | "segment_wait"
  | "segment_entry"
  | "segment_exit"
  | "arrival";

export interface SimulationEventResponse {
  time_minute: number;
  train_code: string;
  event_type: SimulationEventType;
  station_code: string | null;
  from_station_code: string | null;
  to_station_code: string | null;
  segment_code: string | null;
  delay_minutes: number | null;
}

export interface TrainRunResponse {
  train_code: string;
  route_station_codes: string[];
  scheduled_departure_minute: number;
  simulated_departure_minute: number;
  injected_departure_delay_minutes: number;
  scheduled_arrival_minute: number;
  simulated_arrival_minute: number;
  running_minutes: number;
  schedule_deviation_minutes: number;
}

export interface SimulationResponse {
  services: TrainRunResponse[];
  events: SimulationEventResponse[];
  assumptions: string[];
}

export type ImpactType =
  | "direct_delay"
  | "propagated_delay"
  | "combined_delay"
  | "rerouted"
  | "cancelled"
  | "unaffected";

export interface ServiceImpactResponse {
  train_code: string;
  status: "completed" | "cancelled";
  impact_type: ImpactType;
  direct_departure_delay_minutes: number;
  baseline_route_station_codes: string[];
  disrupted_route_station_codes: string[] | null;
  baseline_arrival_minute: number;
  disrupted_arrival_minute: number | null;
  arrival_change_minutes: number | null;
  explanation: string;
}

export interface DisruptionScenarioResponse {
  name: string;
  departure_delays_minutes: Record<string, number>;
  blocked_segment_codes: string[];
  baseline: SimulationResponse;
  disrupted: SimulationResponse;
  impacts: ServiceImpactResponse[];
}

export interface DisruptionDemoResponse {
  scenarios: DisruptionScenarioResponse[];
}

export interface BoundingBoxResponse {
  x: number;
  y: number;
  width: number;
  height: number;
}

export interface InspectionFindingResponse {
  category: string;
  heuristic_score: number;
  bounding_box: BoundingBoxResponse;
}

export interface InspectionSampleResponse {
  sample_id: string;
  expected_label: "clear" | "synthetic_dark_line";
  source_type: "synthetic";
  source_reference: string;
  detector_id: string;
  image_width: number;
  image_height: number;
  findings: InspectionFindingResponse[];
  limitations: string[];
}

export interface InspectionDemoResponse {
  samples: InspectionSampleResponse[];
  overall_limitations: string[];
}

export type PunctualityStatus = "early" | "on_time" | "late";

export interface ServiceMetricResponse {
  train_code: string;
  running_minutes: number;
  schedule_deviation_minutes: number;
  punctuality_status: PunctualityStatus;
}

export interface EventCountResponse {
  event_type: string;
  count: number;
}

export interface SimulationMetricsResponse {
  service_count: number;
  event_count: number;
  average_running_minutes: number;
  average_schedule_deviation_minutes: number;
  average_absolute_schedule_deviation_minutes: number;
  early_service_count: number;
  on_time_service_count: number;
  late_service_count: number;
  punctuality_tolerance_minutes: number;
  services: ServiceMetricResponse[];
  event_counts: EventCountResponse[];
}

export interface ImpactCountResponse {
  impact_type: string;
  count: number;
}

export interface ScenarioAnalyticsResponse {
  name: string;
  baseline: SimulationMetricsResponse;
  disrupted: SimulationMetricsResponse;
  completed_service_count: number;
  cancelled_service_count: number;
  average_arrival_change_minutes: number | null;
  impact_counts: ImpactCountResponse[];
  service_impacts: ServiceImpactResponse[];
}

export interface AnalyticsDemoResponse {
  data_scope: "synthetic";
  baseline: SimulationMetricsResponse;
  disruption_scenarios: ScenarioAnalyticsResponse[];
  limitations: string[];
}

export type CopilotIntent =
  | "service_count"
  | "punctuality"
  | "delay_propagation"
  | "segment_closure"
  | "unsupported";

export interface CopilotDemoResponse {
  question: string;
  answered: boolean;
  intent: CopilotIntent;
  answer: string;
  evidence: string[];
  data_scope: string;
  limitations: string[];
}
