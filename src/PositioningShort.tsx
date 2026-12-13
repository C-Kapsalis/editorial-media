import React from "react";
import {
  AbsoluteFill,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

export type PositioningShortProps = {
  title: string;
  layer: string;
  lines: string[];
  handle: string;
  brandUrl: string;
};

export const defaultProps: PositioningShortProps = {
  title: "Model registry still means three things",
  layer: "Registry",
  lines: [
    "Model registry still means three different things.",
    "Artifact store. Promotion gate. Full lineage workflow.",
    "Loose category names stop helping the buyer choose.",
  ],
  handle: "c_kapsalis_tech",
  brandUrl: "github.com/C-Kapsalis",
};

const BG = "#0B1220";
const ACCENT = "#3ECFCF";
const WHITE = "#FFFFFF";

const BEAT_FRAMES = 150;
const END_CARD_START = 420;

function wrapText(text: string, maxChars = 28): string[] {
  const words = text.trim().split(/\s+/);
  const lines: string[] = [];
  let current = "";
  for (const w of words) {
    const next = current ? `${current} ${w}` : w;
    if (next.length > maxChars && current) {
      lines.push(current);
      current = w;
    } else {
      current = next;
    }
  }
  if (current) lines.push(current);
  return lines.slice(0, 4);
}

const Beat: React.FC<{ text: string; active: boolean; frame: number; fps: number }> = ({
  text,
  active,
  frame,
  fps,
}) => {
  if (!active) return null;
  const enter = spring({
    frame,
    fps,
    config: { damping: 18, stiffness: 120 },
  });
  const opacity = interpolate(enter, [0, 1], [0, 1]);
  const y = interpolate(enter, [0, 1], [28, 0]);
  const lines = wrapText(text);

  return (
    <div
      style={{
        position: "absolute",
        left: 64,
        right: 64,
        top: "42%",
        transform: `translateY(calc(-50% + ${y}px))`,
        opacity,
        textAlign: "center",
      }}
    >
      <div
        style={{
          display: "inline-block",
          background: "rgba(0,0,0,0.55)",
          padding: "28px 36px",
          borderRadius: 12,
          borderLeft: `4px solid ${ACCENT}`,
          maxWidth: "100%",
        }}
      >
        {lines.map((line, i) => (
          <div
            key={i}
            style={{
              color: WHITE,
              fontSize: 48,
              fontWeight: 700,
              lineHeight: 1.25,
              fontFamily:
                'Inter, system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif',
              letterSpacing: "-0.02em",
            }}
          >
            {line}
          </div>
        ))}
      </div>
    </div>
  );
};

const ProgressDots: React.FC<{ beatIndex: number; visible: boolean }> = ({
  beatIndex,
  visible,
}) => {
  if (!visible) return null;
  return (
    <div
      style={{
        position: "absolute",
        bottom: 200,
        left: 0,
        right: 0,
        display: "flex",
        justifyContent: "center",
        gap: 16,
      }}
    >
      {[0, 1, 2].map((i) => (
        <div
          key={i}
          style={{
            width: 12,
            height: 12,
            borderRadius: 6,
            background: i === beatIndex ? ACCENT : "rgba(255,255,255,0.25)",
          }}
        />
      ))}
    </div>
  );
};

const EndCard: React.FC<{
  title: string;
  handle: string;
  brandUrl: string;
  frame: number;
  fps: number;
}> = ({ title, handle, brandUrl, frame, fps }) => {
  const enter = spring({
    frame,
    fps,
    config: { damping: 16, stiffness: 100 },
  });
  const opacity = interpolate(enter, [0, 1], [0, 1]);
  const lines = wrapText(title, 30);

  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        opacity,
        padding: 64,
        textAlign: "center",
      }}
    >
      <div
        style={{
          color: WHITE,
          fontSize: 44,
          fontWeight: 700,
          lineHeight: 1.25,
          fontFamily:
            'Inter, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif',
          marginBottom: 28,
        }}
      >
        {lines.map((l, i) => (
          <div key={i}>{l}</div>
        ))}
      </div>
      <div
        style={{
          color: ACCENT,
          fontSize: 28,
          fontWeight: 600,
          letterSpacing: "0.04em",
          marginBottom: 24,
          fontFamily: "system-ui, sans-serif",
        }}
      >
        Where it sits in the stack
      </div>
      <div
        style={{
          color: "rgba(255,255,255,0.85)",
          fontSize: 28,
          fontFamily: "system-ui, sans-serif",
          marginBottom: 12,
        }}
      >
        {handle}
      </div>
      <div
        style={{
          color: ACCENT,
          fontSize: 26,
          fontFamily: "system-ui, sans-serif",
        }}
      >
        {brandUrl}
      </div>
    </div>
  );
};

export const PositioningShort: React.FC<PositioningShortProps> = ({
  title,
  layer,
  lines,
  handle,
  brandUrl,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const beats = [...lines];
  while (beats.length < 3) beats.push(beats[beats.length - 1] || title);

  const showEnd = frame >= END_CARD_START;
  const beatIndex = Math.min(2, Math.floor(frame / BEAT_FRAMES));
  const beatLocalFrame = frame - beatIndex * BEAT_FRAMES;

  return (
    <AbsoluteFill style={{ backgroundColor: BG }}>
      <div
        style={{
          position: "absolute",
          left: 0,
          top: 0,
          bottom: 0,
          width: 12,
          backgroundColor: ACCENT,
        }}
      />
      <div
        style={{
          position: "absolute",
          left: 48,
          right: 48,
          top: 168,
          height: 3,
          backgroundColor: ACCENT,
          opacity: 0.85,
        }}
      />
      <div
        style={{
          position: "absolute",
          left: 56,
          top: 108,
          color: ACCENT,
          fontSize: 26,
          fontWeight: 700,
          letterSpacing: "0.12em",
          textTransform: "uppercase",
          fontFamily: "system-ui, sans-serif",
        }}
      >
        {layer}
      </div>

      {!showEnd &&
        beats.map((text, i) => (
          <Beat
            key={i}
            text={text}
            active={beatIndex === i}
            frame={beatLocalFrame}
            fps={fps}
          />
        ))}

      <ProgressDots beatIndex={beatIndex} visible={!showEnd} />

      {!showEnd && (
        <div
          style={{
            position: "absolute",
            bottom: 120,
            left: 0,
            right: 0,
            textAlign: "center",
            color: "rgba(255,255,255,0.65)",
            fontSize: 26,
            fontFamily: "system-ui, sans-serif",
          }}
        >
          {handle}
        </div>
      )}

      {showEnd && (
        <EndCard
          title={title}
          handle={handle}
          brandUrl={brandUrl || "github.com/C-Kapsalis"}
          frame={frame - END_CARD_START}
          fps={fps}
        />
      )}
    </AbsoluteFill>
  );
};
