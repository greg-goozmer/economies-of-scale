import { useState } from 'react';
import { costAsset } from '../costsEnvironment';

export const DEFAULT_COST_IMAGE = costAsset('/media/default_cost.png');
export const DEFAULT_COST_VIDEO = costAsset('/media/default_cost.mp4');

export function CostImage({ url, name }: { url: string; name: string }) {
  const [failed, setFailed] = useState(false);
  return <img src={!url || failed ? DEFAULT_COST_IMAGE : url} alt={name}
    onError={() => setFailed(true)} className="cost-image" />;
}

export function CostVideo({ url, image }: { url: string; image: string }) {
  const [failed, setFailed] = useState(false);
  return <video src={!url || failed ? DEFAULT_COST_VIDEO : url}
    poster={image || DEFAULT_COST_IMAGE} onError={() => { if (!failed) setFailed(true); }}
    className="feed-video" autoPlay muted loop playsInline aria-label="Видео издержки" />;
}
