// Ocean Blue - Professional Trust カラーパレット
export const palette = {
  primary: {
    main: '#0ea5e9',
    light: '#38bdf8',
    dark: '#0284c7',
    contrastText: '#ffffff',
  },
  secondary: {
    main: '#64748b',
    light: '#94a3b8',
    dark: '#475569',
    contrastText: '#ffffff',
  },
  error: {
    main: '#ef4444',
    light: '#f87171',
    dark: '#dc2626',
    contrastText: '#ffffff',
  },
  warning: {
    main: '#f59e0b',
    light: '#fbbf24',
    dark: '#d97706',
    contrastText: '#ffffff',
  },
  success: {
    main: '#10b981',
    light: '#34d399',
    dark: '#059669',
    contrastText: '#ffffff',
  },
  info: {
    main: '#3b82f6',
    light: '#60a5fa',
    dark: '#2563eb',
    contrastText: '#ffffff',
  },
  background: {
    default: '#f8fafc',
    paper: '#ffffff',
  },
  text: {
    primary: '#1e293b',
    secondary: '#64748b',
    disabled: '#94a3b8',
  },
  divider: '#e2e8f0',
  // カスタムカラー（AI分析用）
  sentiment: {
    angry: '#ef4444',
    dissatisfied: '#f59e0b',
    request: '#3b82f6',
    normal: '#10b981',
  },
  urgency: {
    high: '#ef4444',
    medium: '#f59e0b',
    low: '#10b981',
  },
  risk: {
    high: '#ef4444',
    low: '#10b981',
  },
} as const;

// 型定義の拡張
declare module '@mui/material/styles' {
  interface Palette {
    sentiment: {
      angry: string;
      dissatisfied: string;
      request: string;
      normal: string;
    };
    urgency: {
      high: string;
      medium: string;
      low: string;
    };
    risk: {
      high: string;
      low: string;
    };
  }
  interface PaletteOptions {
    sentiment?: {
      angry: string;
      dissatisfied: string;
      request: string;
      normal: string;
    };
    urgency?: {
      high: string;
      medium: string;
      low: string;
    };
    risk?: {
      high: string;
      low: string;
    };
  }
}
