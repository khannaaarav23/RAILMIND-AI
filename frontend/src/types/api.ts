export interface StationResponse {
  code: string;
  name: string;
  corridor_order: number;
  state: string | null;
  zone: string | null;
  latitude: number | null;
  longitude: number | null;
  former_codes: string[];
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
  name: string;
  service_type: string;
  full_origin_name: string;
  full_destination_name: string;
  is_partial_route: boolean;
  schedule_source: string;
  schedule_as_of: string;
  origin_station_code: string;
  destination_station_code: string;
  scheduled_departure_minute: number;
  scheduled_arrival_minute: number;
  is_active: boolean;
  stops: TrainStopResponse[];
}

export interface TrainStopResponse {
  sequence: number;
  station_code: string;
  arrival_minute: number | null;
  departure_minute: number | null;
  cumulative_distance_km: number;
}

export interface NetworkResponse {
  stations: StationResponse[];
  track_segments: TrackSegmentResponse[];
  train_services: TrainServiceResponse[];
  catalog: NationalCatalogSummaryResponse;
}

export interface NationalCatalogSummaryResponse {
  snapshot_as_of: string | null;
  station_count: number;
  model_link_count: number;
  train_schedule_count: number;
  timetable_stop_count: number;
  simulation_service_count: number;
  dataset_source: string;
  license: string;
  data_note: string;
  model_note: string;
}

export interface CatalogTrainItemResponse {
  code: string;
  name: string;
  service_type: string;
  full_origin_name: string;
  full_destination_name: string;
  origin_station_code: string;
  destination_station_code: string;
  scheduled_departure_minute: number;
  scheduled_arrival_minute: number;
  schedule_as_of: string;
  is_partial_route: boolean;
  stop_count: number;
  is_simulation_example: boolean;
}

export interface CatalogTrainPageResponse {
  items: CatalogTrainItemResponse[];
  total: number;
  offset: number;
  limit: number;
}

export interface StationServiceStopResponse {
  code: string;
  name: string;
  service_type: string;
  arrival_minute: number | null;
  departure_minute: number | null;
}

export interface StationCatalogDetailResponse {
  station: StationResponse;
  model_link_count: number;
  service_count: number;
  service_offset: number;
  service_limit: number;
  model_links: TrackSegmentResponse[];
  scheduled_services: StationServiceStopResponse[];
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

export interface DisruptionRunRequest {
  name: string;
  departure_delays_minutes: Record<string, number>;
  blocked_segment_codes: string[];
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
  data_scope: "public_timetable_and_simulated_results";
  baseline: SimulationMetricsResponse;
  disruption_scenarios: ScenarioAnalyticsResponse[];
  limitations: string[];
}

export type CopilotIntent =
  | "service_count"
  | "punctuality"
  | "delay_propagation"
  | "segment_closure"
  | "station_details"
  | "train_details"
  | "network_overview"
  | "data_provenance"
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

export type UserRole = "viewer" | "admin";

export interface UserResponse {
  id: number;
  email: string;
  display_name: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: "bearer";
  expires_in_seconds: number;
  user: UserResponse;
}

export interface SignupRequest {
  display_name: string;
  email: string;
  password: string;
}
