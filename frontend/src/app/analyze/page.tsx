/**
 * Analyze page — supports both multi-image upload and URL analysis.
 *
 * Anti-caching guarantees:
 *   - analysisKey counter: incremented on every new analysis so that React
 *     unmounts and remounts <ResultsViewer> and <UploadZone> completely,
 *     preventing any stale child-component state from persisting.
 *   - clearState() is called first and results are set only after the API
 *     returns, so the previous result is never shown for the new image.
 *   - The API client adds a ?_t=<timestamp> to every request.
 */

'use client';

import React, { useState, useCallback, useRef } from 'react';
import Link from 'next/link';
import Button from '@/components/ui/Button';
import Card from '@/components/ui/Card';
import UploadZone from '@/components/UploadZone';
import URLInput from '@/components/URLInput';
import ResultsViewer from '@/components/ResultsViewer';
import type { MultiAnalysisResponse } from '@/lib/types';
import { apiClient } from '@/lib/api';

type AnalysisMode = 'upload' | 'url';
type AnalysisStatus = 'idle' | 'analyzing' | 'done' | 'error';

/**
 * Safely converts a FastAPI error `detail` value into a plain string.
 *
 * FastAPI returns `detail` as:
 *   - string   → use as-is
 *   - object   → { msg: "...", type: "..." }  → use obj.msg
 *   - array    → Pydantic validation errors: [{ msg, loc, type }] → join msgs
 *
 * Prevents React error: "Objects are not valid as a React child"
 */
function extractErrorMessage(err: any, fallback: string): string {
    const detail = err?.response?.data?.detail;

    if (detail !== undefined && detail !== null) {
        if (typeof detail === 'string') return detail;
        if (Array.isArray(detail)) {
            const msgs = detail
                .map((item: any) => typeof item?.msg === 'string' ? item.msg : JSON.stringify(item))
                .join('; ');
            return msgs || fallback;
        }
        if (typeof detail === 'object') {
            return typeof detail.msg === 'string' ? detail.msg : JSON.stringify(detail);
        }
    }

    if (typeof err?.message === 'string' && err.message) return err.message;
    return fallback;
}

// Steps shown in the spinning loader
const UPLOAD_STEPS: [string, string][] = [
    ['🤖', 'Scanning UI elements with YOLOv8…'],
    ['📝', 'Extracting text with EasyOCR…'],
    ['🧠', 'Classifying dark patterns with BERT…'],
];
const URL_STEPS: [string, string][] = [
    ['🌐', 'Fetching page & taking screenshot…'],
    ['📝', 'Extracting text from page…'],
    ['🤖', 'Running YOLOv8 visual detection…'],
    ['🧠', 'Classifying dark patterns with BERT…'],
    ['⚖️', 'Computing risk score…'],
];

export default function AnalyzePage() {
    const [mode, setMode] = useState<AnalysisMode>('upload');
    const [status, setStatus] = useState<AnalysisStatus>('idle');
    const [results, setResults] = useState<MultiAnalysisResponse | null>(null);
    const [error, setError] = useState<string>('');
    const [selectedFiles, setSelectedFiles] = useState<File[]>([]);
    const [previewUrls, setPreviewUrls] = useState<string[]>([]);
    const [analyzedUrl, setAnalyzedUrl] = useState<string>('');

    /**
     * analysisKey — incremented before every new analysis.
     * Passed as `key` prop to ResultsViewer and UploadZone so React fully
     * unmounts them, clearing all child-component state (no stale results).
     */
    const [analysisKey, setAnalysisKey] = useState<number>(0);

    // Ref that tracks whether we are currently mid-analysis so a second click
    // from the upload zone is ignored if an analysis is already underway.
    const analyzingRef = useRef(false);

    // ── Helpers ───────────────────────────────────────────────────────────────

    /** Revoke object-URLs and reset all UI state before starting a new analysis. */
    const clearState = useCallback(() => {
        previewUrls.forEach(u => URL.revokeObjectURL(u));
        setPreviewUrls([]);
        setSelectedFiles([]);
        setResults(null);        // ← clear previous results immediately
        setError('');
        setAnalyzedUrl('');
    }, [previewUrls]);

    // ── Handlers ──────────────────────────────────────────────────────────────

    const handleFilesSelect = useCallback(async (files: File[]) => {
        if (analyzingRef.current) {
            console.warn('[UI] Analysis already in progress — ignoring duplicate upload');
            return;
        }
        analyzingRef.current = true;

        // 1. Clear ALL old state synchronously before the async API call
        previewUrls.forEach(u => URL.revokeObjectURL(u));
        const newPreviews = files.map(f => URL.createObjectURL(f));

        // 2. Increment key so React unmounts the old ResultsViewer/UploadZone
        setAnalysisKey(k => k + 1);
        setResults(null);
        setError('');
        setAnalyzedUrl('');
        setSelectedFiles(files);
        setPreviewUrls(newPreviews);
        setStatus('analyzing');

        console.log(
            `[UI] New upload #${analysisKey + 1} — files:`,
            files.map(f => f.name)
        );

        try {
            const response = await apiClient.analyzeImages(files);
            console.log('[UI] Analysis response received:', response);
            setResults(response);
            setStatus('done');
        } catch (err: any) {
            setError(extractErrorMessage(err, 'Failed to analyze image(s). Please try again.'));
            setStatus('error');
        } finally {
            analyzingRef.current = false;
        }
    }, [analysisKey, previewUrls]);

    const handleURLSubmit = useCallback(async (url: string) => {
        if (analyzingRef.current) return;
        analyzingRef.current = true;

        previewUrls.forEach(u => URL.revokeObjectURL(u));
        setAnalysisKey(k => k + 1);
        setResults(null);
        setError('');
        setSelectedFiles([]);
        setPreviewUrls([]);
        setAnalyzedUrl(url);
        setStatus('analyzing');

        console.log(`[UI] New URL analysis #${analysisKey + 1} — url: ${url}`);

        try {
            const response = await apiClient.analyzeURL(url);
            console.log('[UI] URL analysis response:', response);
            setResults(response);
            setStatus('done');
        } catch (err: any) {
            setError(extractErrorMessage(err, 'Failed to analyze URL. Please try again.'));
            setStatus('error');
        } finally {
            analyzingRef.current = false;
        }
    }, [analysisKey, previewUrls]);

    const handleReset = useCallback(() => {
        analyzingRef.current = false;
        clearState();
        setStatus('idle');
        setAnalysisKey(k => k + 1);   // remount inputs so old files are cleared
    }, [clearState]);

    // ── Derived values ────────────────────────────────────────────────────────

    const spinnerSteps = mode === 'url' ? URL_STEPS : UPLOAD_STEPS;
    const spinnerTitle = mode === 'url'
        ? `Analyzing ${analyzedUrl || 'website'}…`
        : `Analyzing ${selectedFiles.length > 1 ? `${selectedFiles.length} images` : 'image'}…`;

    // ── Render ────────────────────────────────────────────────────────────────

    return (
        <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50 dark:from-gray-900 dark:via-gray-800 dark:to-gray-900">

            {/* ── Header ── */}
            <header className="container mx-auto px-4 py-6">
                <nav className="flex items-center justify-between">
                    <Link href="/" className="flex items-center gap-2 hover:opacity-80 transition-opacity">
                        <span className="text-3xl">🔍</span>
                        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">
                            Dark Pattern Detector
                        </h1>
                    </Link>
                    {status !== 'idle' && (
                        <Button variant="outline" onClick={handleReset}>
                            New Analysis
                        </Button>
                    )}
                </nav>
            </header>

            <main className="container mx-auto px-4 py-8 max-w-5xl">

                {/* Page heading */}
                <div className="text-center mb-8 animate-fade-in">
                    <h2 className="text-4xl font-bold text-gray-900 dark:text-white mb-3">
                        Analyze for Dark Patterns
                    </h2>
                    <p className="text-lg text-gray-600 dark:text-gray-300">
                        Upload screenshots or enter a URL — each analysis is fully independent
                    </p>
                </div>

                {/* ── IDLE: input area ── */}
                {status === 'idle' && (
                    <div className="animate-slide-up">

                        {/* Mode toggle */}
                        <div className="flex justify-center mb-8">
                            <div className="inline-flex bg-gray-100 dark:bg-gray-800 rounded-xl p-1 gap-1">
                                <button
                                    id="mode-upload"
                                    onClick={() => setMode('upload')}
                                    className={`px-6 py-3 rounded-lg text-sm font-semibold transition-all duration-200 ${mode === 'upload'
                                            ? 'bg-white dark:bg-gray-700 text-indigo-600 shadow-md'
                                            : 'text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white'
                                        }`}
                                >
                                    📷 Upload Screenshots
                                </button>
                                <button
                                    id="mode-url"
                                    onClick={() => setMode('url')}
                                    className={`px-6 py-3 rounded-lg text-sm font-semibold transition-all duration-200 ${mode === 'url'
                                            ? 'bg-white dark:bg-gray-700 text-indigo-600 shadow-md'
                                            : 'text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white'
                                        }`}
                                >
                                    🌐 Analyze URL
                                </button>
                            </div>
                        </div>

                        {/* Input card */}
                        <Card className="mb-8">
                            {mode === 'upload' ? (
                                <div>
                                    <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-1">
                                        Upload Screenshots
                                    </h3>
                                    <p className="text-sm text-gray-500 dark:text-gray-400 mb-4">
                                        Select one or more images — each upload triggers a fresh independent analysis
                                    </p>
                                    {/* key=analysisKey forces UploadZone to remount and clear its internal state */}
                                    <UploadZone key={`uz-${analysisKey}`} onFilesSelect={handleFilesSelect} />
                                </div>
                            ) : (
                                <div>
                                    <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-1">
                                        Analyze a Website URL
                                    </h3>
                                    <p className="text-sm text-gray-500 dark:text-gray-400 mb-4">
                                        Enter any URL — the backend fetches the page, screenshots it, and runs
                                        the full detection pipeline
                                    </p>
                                    <URLInput onSubmit={handleURLSubmit} />
                                </div>
                            )}
                        </Card>

                        {/* How it works */}
                        <h3 className="text-2xl font-bold text-center text-gray-900 dark:text-white mb-6">
                            How It Works
                        </h3>
                        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                            <Card hover className="text-center">
                                <div className="text-4xl mb-3">{mode === 'url' ? '🌐' : '📸'}</div>
                                <h4 className="font-semibold text-gray-900 dark:text-white mb-2">1. Input</h4>
                                <p className="text-sm text-gray-600 dark:text-gray-400">
                                    {mode === 'url'
                                        ? 'Enter a URL — page is fetched and screenshotted automatically'
                                        : 'Upload one or more UI screenshots for batch analysis'}
                                </p>
                            </Card>
                            <Card hover className="text-center">
                                <div className="text-4xl mb-3">🤖</div>
                                <h4 className="font-semibold text-gray-900 dark:text-white mb-2">2. Detect</h4>
                                <p className="text-sm text-gray-600 dark:text-gray-400">
                                    YOLOv8 scans visuals, EasyOCR extracts text, BERT classifies dark patterns
                                </p>
                            </Card>
                            <Card hover className="text-center">
                                <div className="text-4xl mb-3">📊</div>
                                <h4 className="font-semibold text-gray-900 dark:text-white mb-2">3. Report</h4>
                                <p className="text-sm text-gray-600 dark:text-gray-400">
                                    {mode === 'url'
                                        ? 'Pattern cards, pie chart, bar graph & risk score'
                                        : 'Per-image results with pattern cards and comparison charts'}
                                </p>
                            </Card>
                        </div>
                    </div>
                )}

                {/* ── ANALYZING spinner ── */}
                {status === 'analyzing' && (
                    <Card className="text-center py-16 animate-fade-in">
                        <div className="inline-block animate-spin rounded-full h-16 w-16 border-4 border-indigo-200 border-t-indigo-600 mb-6" />
                        <h3 className="text-2xl font-semibold text-gray-900 dark:text-white mb-2">
                            {spinnerTitle}
                        </h3>
                        <p className="text-gray-500 dark:text-gray-400 mb-6 text-sm">
                            Running AI detection pipeline — please wait…
                        </p>
                        <div className="max-w-sm mx-auto space-y-3">
                            {spinnerSteps.map(([icon, text]) => (
                                <div key={text} className="flex items-center gap-3 text-sm text-gray-500 dark:text-gray-400">
                                    <span className="text-lg">{icon}</span>
                                    <span>{text}</span>
                                </div>
                            ))}
                        </div>
                    </Card>
                )}

                {/* ── ERROR ── */}
                {status === 'error' && (
                    <Card className="animate-fade-in">
                        <div className="text-center py-8">
                            <div className="text-6xl mb-4">⚠️</div>
                            <h3 className="text-2xl font-semibold text-gray-900 dark:text-white mb-3">
                                Analysis Failed
                            </h3>
                            <p className="text-red-600 dark:text-red-400 mb-6 max-w-md mx-auto">{error}</p>
                            <Button onClick={handleReset}>Try Again</Button>
                        </div>
                    </Card>
                )}

                {/* ── RESULTS ── */}
                {status === 'done' && results && (
                    <div className="animate-fade-in space-y-6">

                        {/* Image thumbnails (upload mode) */}
                        {previewUrls.length > 0 && (
                            <Card>
                                <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-3">
                                    Analysed Image{previewUrls.length > 1 ? 's' : ''}
                                </h3>
                                <div className={`grid gap-3 ${previewUrls.length === 1 ? 'grid-cols-1 max-w-xs' : 'grid-cols-2 md:grid-cols-4'
                                    }`}>
                                    {previewUrls.slice(0, 4).map((url, idx) => (
                                        <div key={`${analysisKey}-${idx}`} className="rounded-lg overflow-hidden border border-gray-200 dark:border-gray-700">
                                            <img
                                                src={url}
                                                alt={`Screenshot ${idx + 1}`}
                                                className="w-full h-40 object-cover bg-gray-50 dark:bg-gray-800"
                                            />
                                            <p className="text-xs text-center text-gray-500 dark:text-gray-400 py-1 px-2 truncate">
                                                {selectedFiles[idx]?.name}
                                            </p>
                                        </div>
                                    ))}
                                    {previewUrls.length > 4 && (
                                        <div className="rounded-lg border border-gray-200 dark:border-gray-700 flex items-center justify-center h-40 bg-gray-50 dark:bg-gray-800">
                                            <span className="text-gray-500 dark:text-gray-400 text-sm font-medium">
                                                +{previewUrls.length - 4} more
                                            </span>
                                        </div>
                                    )}
                                </div>
                            </Card>
                        )}

                        {/*
                          * key=analysisKey ensures ResultsViewer is FULLY remounted on every
                          * new analysis — no stale internal charts / state from previous run.
                          */}
                        <ResultsViewer key={`rv-${analysisKey}`} results={results} />

                        {/* Action buttons */}
                        <div className="flex justify-center gap-4 mt-4">
                            <Button onClick={handleReset}>Analyze Another</Button>
                            <Link href="/">
                                <Button variant="outline">Back to Home</Button>
                            </Link>
                        </div>
                    </div>
                )}
            </main>

            {/* Footer */}
            <footer className="container mx-auto px-4 py-8 mt-16 border-t border-gray-200 dark:border-gray-700">
                <div className="text-center text-gray-600 dark:text-gray-400">
                    <p className="mb-2">Dark Pattern Detection System • B.Tech Major Project</p>
                    <p className="text-sm">Powered by YOLOv8 · EasyOCR · BERT · FastAPI · Google Gemini Vision</p>
                </div>
            </footer>
        </div>
    );
}
