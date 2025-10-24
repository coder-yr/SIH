// API configuration
// Use Vite's import.meta.env instead of process.env
export const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';
export const UPLOAD_BASE_URL = import.meta.env.VITE_UPLOAD_URL || 'http://localhost:8000/api/v1';

// Other configuration constants
export const APP_VERSION = '1.0.0';
export const APP_NAME = 'DPR Quality Assessment System';

// Analysis configuration
export const ANALYSIS_POLL_INTERVAL = 5000; // 5 seconds
export const MAX_RETRY_ATTEMPTS = 3;

// File upload configuration
export const MAX_FILE_SIZE = 50 * 1024 * 1024; // 50MB
export const SUPPORTED_FILE_TYPES = ['pdf', 'doc', 'docx'];
