import React from "react";
import { Composition } from "remotion";
import { PositioningShort, defaultProps, PositioningShortProps } from "./PositioningShort";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="PositioningShort"
        component={PositioningShort}
        durationInFrames={450}
        fps={30}
        width={1080}
        height={1920}
        defaultProps={defaultProps}
      />
    </>
  );
};
