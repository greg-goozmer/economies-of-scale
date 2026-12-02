export const COSTS_DEMO = import.meta.env.VITE_COSTS_DEMO === 'true';
export const costAsset = (path: string) => `${import.meta.env.BASE_URL}${path.replace(/^\//, '')}`;
