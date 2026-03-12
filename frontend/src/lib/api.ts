/**
 * API client for communicating with the Dark Pattern Detection backend.
 *
 * Endpoints:
 *   GET  /api/health          — Health check
 *   POST /api/analyze/upload  — Image upload  (multipart/form-data, field: 'files')
 *   POST /api/analyze/url     — URL analysis  (JSON body: { "url": "..." })
 *   GET  /api/patterns        — Supported pattern types
 *
 * Anti-caching measures applied on every request:
 *   - Cache-Control: no-cache, no-store   (header)
 *   - Pragma: no-cache                    (header)
 *   - _t=<timestamp>                      (query-string cache-buster)
 */

import axios, { AxiosInstance, AxiosError } from 'axios';
import type { MultiAnalysisResponse, HealthResponse, PatternsResponse } from './types';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

/** Unique request counter visible in browser console */
let _reqCounter = 0;

class APIClient {
    private client: AxiosInstance;

    constructor() {
        this.client = axios.create({
            baseURL: API_BASE_URL,
            timeout: 180_000,   // 3 min — URL analysis can be slow
        });

        // ── Request interceptor ───────────────────────────────────────────────
        this.client.interceptors.request.use((config) => {
            _reqCounter++;
            const rid = _reqCounter;

            // Add cache-busting timestamp to every request URL
            config.params = { ...config.params, _t: Date.now() };

            // Force browser & proxy not to cache responses
            config.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate';
            config.headers['Pragma'] = 'no-cache';
            config.headers['Expires'] = '0';

            console.log(
                `[API #${rid}] ${config.method?.toUpperCase()} ${config.url}`,
                config.data instanceof FormData
                    ? `(FormData — ${[...config.data.keys()].join(', ')})`
                    : config.data ?? ''
            );
            return config;
        });

        // ── Response interceptor ──────────────────────────────────────────────
        this.client.interceptors.response.use(
            (response) => {
                console.log(`[API] ✅ ${response.status}`, response.data);
                return response;
            },
            (error: AxiosError) => {
                console.error(
                    `[API] ❌ ${error.response?.status}`,
                    error.response?.data || error.message
                );
                return Promise.reject(error);
            }
        );
    }

    async checkHealth(): Promise<HealthResponse> {
        const r = await this.client.get<HealthResponse>('/api/health');
        return r.data;
    }

    /**
     * Analyze one or more images.
     *
     * IMPORTANT: Do NOT set Content-Type manually for FormData.
     * Axios sets it automatically with the correct multipart boundary.
     * Setting it manually causes the backend to reject the request.
     */
    async analyzeImages(files: File[]): Promise<MultiAnalysisResponse> {
        console.log(
            `[API] 📸 Uploading ${files.length} file(s):`,
            files.map(f => `${f.name} (${(f.size / 1024).toFixed(1)} KB)`)
        );

        const formData = new FormData();
        files.forEach(file => {
            // Field name 'files' matches the backend List[UploadFile] parameter
            formData.append('files', file, file.name);
        });

        // Log FormData contents for debugging
        console.log('[API] FormData fields:', [...formData.keys()]);

        const r = await this.client.post<MultiAnalysisResponse>(
            '/api/analyze/upload',
            formData,
            // ← Do NOT specify Content-Type here; axios handles multipart/form-data automatically
        );
        return r.data;
    }

    /**
     * Analyze a website URL.
     * Sends JSON body: { "url": "https://..." }
     */
    async analyzeURL(url: string): Promise<MultiAnalysisResponse> {
        console.log(`[API] 🌐 Analyzing URL: ${url}`);
        const r = await this.client.post<MultiAnalysisResponse>(
            '/api/analyze/url',
            { url },
            { headers: { 'Content-Type': 'application/json' } }
        );
        return r.data;
    }

    async getPatternTypes(): Promise<PatternsResponse> {
        const r = await this.client.get<PatternsResponse>('/api/patterns');
        return r.data;
    }
}

export const apiClient = new APIClient();
export default APIClient;
