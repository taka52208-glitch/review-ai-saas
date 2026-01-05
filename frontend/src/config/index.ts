/**
 * Application configuration
 * Uses Vite environment variables
 */

export const config = {
  // API Base URL - defaults to localhost for development
  apiBaseUrl: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8432',

  // Application
  appName: 'Review AI',
  appVersion: '0.1.0',
} as const;
