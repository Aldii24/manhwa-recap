import type { Anim } from "./timeline";

/**
 * Every still is drawn over-scaled so pan/zoom never reveals a black edge.
 *
 * With a scale of s, the image overflows the frame by (s - 1) total, i.e. (s - 1)/2 on
 * each side. So the maximum safe translate (as a fraction of the frame dimension) is
 * (s - 1)/2. At BASE_SCALE = 1.2 that is 0.10 (10%). We pan up to PAN = 0.08 to keep a
 * safety margin, and zooms run between 1.2 and 1.32 so they always stay covered too.
 */
export const BASE_SCALE = 1.2;
export const MAX_ZOOM = 1.32;
const PAN = 0.08; // < (BASE_SCALE - 1)/2 = 0.10, so the frame is always fully covered
const DIAG_X = 0.06;
const DIAG_Y = 0.05;

export interface Transform {
  scale: number;
  tx: number; // fraction of frame width
  ty: number; // fraction of frame height
}

const lerp = (a: number, b: number, p: number): number => a + (b - a) * p;

/** `p` is eased progress in [0, 1]. */
export const kenBurns = (anim: Anim, p: number): Transform => {
  switch (anim) {
    case "zoomIn":
      return { scale: lerp(BASE_SCALE, MAX_ZOOM, p), tx: 0, ty: 0 };
    case "zoomOut":
      return { scale: lerp(MAX_ZOOM, BASE_SCALE, p), tx: 0, ty: 0 };
    case "panLeft":
      return { scale: BASE_SCALE, tx: lerp(PAN, -PAN, p), ty: 0 };
    case "panRight":
      return { scale: BASE_SCALE, tx: lerp(-PAN, PAN, p), ty: 0 };
    case "panUp":
      return { scale: BASE_SCALE, tx: 0, ty: lerp(PAN, -PAN, p) };
    case "panDown":
      return { scale: BASE_SCALE, tx: 0, ty: lerp(-PAN, PAN, p) };
    case "diag":
      return {
        scale: BASE_SCALE,
        tx: lerp(-DIAG_X, DIAG_X, p),
        ty: lerp(-DIAG_Y, DIAG_Y, p),
      };
    default:
      return { scale: BASE_SCALE, tx: 0, ty: 0 };
  }
};

export const toCss = (t: Transform, width: number, height: number): string =>
  `translate(${t.tx * width}px, ${t.ty * height}px) scale(${t.scale})`;
