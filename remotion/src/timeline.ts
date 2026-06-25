export type Anim =
  | "zoomIn"
  | "zoomOut"
  | "panLeft"
  | "panRight"
  | "panUp"
  | "panDown"
  | "diag";

// Type aliases (not interfaces) so they satisfy Remotion's `Record<string, unknown>`
// props constraint without an explicit index signature.
export type TimelineScene = {
  id: number;
  image: string; // path relative to the Remotion public dir
  startFrame: number;
  durationFrames: number;
  animation: Anim;
};

export type Timeline = {
  part: number | null;
  fps: number;
  width: number;
  height: number;
  audio: string | null; // path relative to the public dir, or null
  scenes: TimelineScene[];
};

export const totalFrames = (t: Timeline): number =>
  Math.max(
    t.scenes.reduce((sum, s) => sum + s.durationFrames, 0),
    1
  );
