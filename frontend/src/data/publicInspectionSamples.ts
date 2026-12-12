export type RailDefectClass = "Spalling" | "Wheel burn" | "Squat";

export interface PublicInspectionSample {
  id: string;
  image: string;
  originalFile: string;
  defectClass: RailDefectClass;
  classId: 0 | 1 | 2;
  centerX: number;
  centerY: number;
  width: number;
  height: number;
}

export const PUBLIC_INSPECTION_SAMPLES: PublicInspectionSample[] = [
  {
    id: "spalling-01",
    image: "/inspection/spalling-01.jpg",
    originalFile: "mosun (1).jpg",
    defectClass: "Spalling",
    classId: 0,
    centerX: 0.2247596153846154,
    centerY: 0.7463942307692308,
    width: 0.06971153846153846,
    height: 0.08413461538461539,
  },
  {
    id: "spalling-02",
    image: "/inspection/spalling-02.jpg",
    originalFile: "mosun (1003).jpg",
    defectClass: "Spalling",
    classId: 0,
    centerX: 0.4591346153846154,
    centerY: 0.6742788461538461,
    width: 0.08653846153846154,
    height: 0.09375,
  },
  {
    id: "wheel-burn-01",
    image: "/inspection/wheel-burn-01.jpg",
    originalFile: "mosun (1043).jpg",
    defectClass: "Wheel burn",
    classId: 1,
    centerX: 0.5084134615384616,
    centerY: 0.5384615384615385,
    width: 0.10336538461538462,
    height: 0.08173076923076923,
  },
  {
    id: "wheel-burn-02",
    image: "/inspection/wheel-burn-02.jpg",
    originalFile: "mosun (1058).jpg",
    defectClass: "Wheel burn",
    classId: 1,
    centerX: 0.4555288461538462,
    centerY: 0.6514423076923077,
    width: 0.10817307692307693,
    height: 0.0625,
  },
  {
    id: "squat-01",
    image: "/inspection/squat-01.jpg",
    originalFile: "mosun (1001).jpg",
    defectClass: "Squat",
    classId: 2,
    centerX: 0.7620192307692308,
    centerY: 0.84375,
    width: 0.12980769230769232,
    height: 0.10096153846153846,
  },
  {
    id: "squat-02",
    image: "/inspection/squat-02.jpg",
    originalFile: "mosun (1047).jpg",
    defectClass: "Squat",
    classId: 2,
    centerX: 0.23076923076923078,
    centerY: 0.6045673076923077,
    width: 0.07692307692307693,
    height: 0.13701923076923078,
  },
];
