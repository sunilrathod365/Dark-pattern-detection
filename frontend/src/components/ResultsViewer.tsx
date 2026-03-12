/**
 * ResultsViewer — displays analysis results for both upload and URL modes.
 *
 * Upload mode: per-image tabs + pattern cards + graphs
 * URL mode:    domain info + page title + text preview + risk badge + pattern cards + graphs
 */

'use client';

import React, { useState } from 'react';
import PatternCard from './PatternCard';
import GraphReport from './GraphReport';
import type { MultiAnalysisResponse, ImageResult, RiskLevel } from '@/lib/types';
import { formatProcessingTime } from '@/lib/utils';

interface ResultsViewerProps {
    results: MultiAnalysisResponse;
}

// ── Risk badge colours ─────────────────────────────────────────────────────────
const RISK_BADGE: Record<RiskLevel, string> = {
    Low: 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-400',
    Medium: 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400',
    High: 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400',
    Critical: 'bg-purple-100 text-purple-700 dark:bg-purple-900/30 dark:text-purple-400',
};

const RISK_ICON: Record<RiskLevel, string> = {
    Low: '🟢', Medium: '🟡', High: '🔴', Critical: '🚨',
};

// ── URL info card ──────────────────────────────────────────────────────────────
function URLInfoCard({ results }: { results: MultiAnalysisResponse }) {
    const { url, domain, page_title, risk_score, extracted_text_preview } = results;
    const [showText, setShowText] = useState(false);

    return (
        <div className="bg-gradient-to-br from-blue-50 to-indigo-50 dark:from-blue-900/20 dark:to-indigo-900/20 rounded-2xl border border-blue-200 dark:border-blue-800 p-5 space-y-3">
            <div className="flex items-start justify-between gap-4 flex-wrap">
                <div className="space-y-1">
                    <div className="flex items-center gap-2">
                        <span className="text-2xl">🌐</span>
                        <span className="font-bold text-gray-900 dark:text-white text-lg">{domain}</span>
                    </div>
                    {page_title && page_title !== 'Unknown Page' && (
                        <p className="text-sm text-gray-600 dark:text-gray-400 ml-9">
                            📄 {page_title}
                        </p>
                    )}
                    {url && (
                        <a
                            href={url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="text-xs text-indigo-600 dark:text-indigo-400 hover:underline ml-9 block truncate max-w-sm"
                        >
                            {url}
                        </a>
                    )}
                </div>

                {risk_score && (
                    <span className={`px-4 py-2 rounded-xl text-sm font-bold border ${RISK_BADGE[risk_score as RiskLevel]} border-current/20 flex items-center gap-2`}>
                        {RISK_ICON[risk_score as RiskLevel]} {risk_score} Risk
                    </span>
                )}
            </div>

            {/* Extracted text preview */}
            {extracted_text_preview && (
                <div className="mt-2">
                    <button
                        onClick={() => setShowText(v => !v)}
                        className="text-xs font-semibold text-indigo-600 dark:text-indigo-400 hover:underline flex items-center gap-1"
                    >
                        {showText ? '▲ Hide' : '▼ Show'} extracted page text
                    </button>
                    {showText && (
                        <div className="mt-2 bg-white dark:bg-gray-900 rounded-lg border border-gray-200 dark:border-gray-700 p-3 text-xs text-gray-600 dark:text-gray-400 leading-relaxed max-h-32 overflow-y-auto">
                            {extracted_text_preview}
                        </div>
                    )}
                </div>
            )}
        </div>
    );
}

// ── Main component ─────────────────────────────────────────────────────────────
export default function ResultsViewer({ results }: ResultsViewerProps) {
    const { results: imageResults, total_images, processing_time, source } = results;
    const totalPatterns = imageResults.reduce((s, r) => s + r.total_patterns, 0);
    const isUrl = source === 'url';

    const [activeIdx, setActiveIdx] = useState(0);
    const activeResult: ImageResult | undefined = imageResults[activeIdx];

    // Summary banner gradient differs by mode
    const bannerGradient = isUrl
        ? 'bg-gradient-to-r from-blue-600 via-indigo-600 to-violet-600'
        : 'bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-600';

    return (
        <div className="w-full animate-fade-in space-y-6">

            {/* ── Summary banner ── */}
            <div className={`${bannerGradient} rounded-2xl p-6 text-white shadow-lg`}>
                <div className="flex items-center gap-3 mb-3">
                    <span className="text-3xl">{isUrl ? '🌐' : '📸'}</span>
                    <h2 className="text-2xl font-bold">
                        {isUrl ? 'URL Analysis Complete ✅' : 'Analysis Complete ✅'}
                    </h2>
                </div>
                <div className="flex flex-wrap gap-6 text-sm">
                    <div>
                        <span className="opacity-75">{isUrl ? 'Source:' : 'Images Analysed:'}</span>{' '}
                        <span className="font-bold text-lg">
                            {isUrl ? (results.domain || 'Website') : total_images}
                        </span>
                    </div>
                    <div>
                        <span className="opacity-75">Total Patterns:</span>{' '}
                        <span className="font-bold text-lg">{totalPatterns}</span>
                    </div>
                    <div>
                        <span className="opacity-75">Processing Time:</span>{' '}
                        <span className="font-bold text-lg">{formatProcessingTime(processing_time)}</span>
                    </div>
                    {isUrl && results.risk_score && (
                        <div>
                            <span className="opacity-75">Risk Level:</span>{' '}
                            <span className="font-bold text-lg">
                                {RISK_ICON[results.risk_score as RiskLevel]} {results.risk_score}
                            </span>
                        </div>
                    )}
                </div>
            </div>

            {/* ── URL info card (URL mode only) ── */}
            {isUrl && <URLInfoCard results={results} />}

            {/* ── Per-image tabs (upload mode with >1 image) ── */}
            {!isUrl && imageResults.length > 1 && (
                <div className="flex flex-wrap gap-2">
                    {imageResults.map((r, idx) => (
                        <button
                            key={idx}
                            onClick={() => setActiveIdx(idx)}
                            className={`px-4 py-2 rounded-xl text-sm font-medium transition-all duration-200 border ${activeIdx === idx
                                    ? 'bg-indigo-600 text-white border-indigo-600 shadow-md'
                                    : 'bg-white dark:bg-gray-800 text-gray-700 dark:text-gray-300 border-gray-200 dark:border-gray-700 hover:border-indigo-400'
                                }`}
                        >
                            🖼️ {r.image_name.length > 22 ? '…' + r.image_name.slice(-20) : r.image_name}
                            <span className={`ml-2 inline-flex items-center justify-center w-5 h-5 rounded-full text-xs font-bold ${activeIdx === idx ? 'bg-white text-indigo-600' : 'bg-indigo-100 text-indigo-700'
                                }`}>
                                {r.total_patterns}
                            </span>
                        </button>
                    ))}
                </div>
            )}

            {/* ── Active result: pattern cards ── */}
            {activeResult && (
                <div className="bg-white dark:bg-gray-800 rounded-2xl border border-gray-200 dark:border-gray-700 p-6 shadow-sm">
                    <div className="flex items-center justify-between mb-4 flex-wrap gap-3">
                        <div>
                            <h3 className="text-lg font-semibold text-gray-900 dark:text-white">
                                {isUrl ? '🔍 Detected Dark Patterns' : activeResult.image_name}
                            </h3>
                            <p className="text-sm text-gray-500 dark:text-gray-400">
                                {activeResult.total_patterns} dark pattern{activeResult.total_patterns !== 1 ? 's' : ''} detected
                            </p>
                        </div>

                        {/* Severity mini-summary */}
                        <div className="flex gap-2 text-xs flex-wrap">
                            <span className="px-2.5 py-1 rounded-full bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400 font-semibold">
                                🔴 {activeResult.patterns.filter(p => p.severity === 'high').length} High
                            </span>
                            <span className="px-2.5 py-1 rounded-full bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400 font-semibold">
                                🟡 {activeResult.patterns.filter(p => p.severity === 'medium').length} Med
                            </span>
                            <span className="px-2.5 py-1 rounded-full bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400 font-semibold">
                                🟢 {activeResult.patterns.filter(p => p.severity === 'low').length} Low
                            </span>
                        </div>
                    </div>

                    {activeResult.total_patterns === 0 ? (
                        <div className="text-center py-10">
                            <div className="text-5xl mb-3">✅</div>
                            <h4 className="text-lg font-semibold text-gray-900 dark:text-white mb-1">
                                No Dark Patterns Detected
                            </h4>
                            <p className="text-gray-500 dark:text-gray-400 text-sm">
                                This interface appears to follow ethical design practices!
                            </p>
                        </div>
                    ) : (
                        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                            {activeResult.patterns.map((detection, idx) => (
                                <PatternCard key={idx} detection={detection} />
                            ))}
                        </div>
                    )}
                </div>
            )}

            {/* ── Graph Report ── */}
            <GraphReport
                results={imageResults}
                riskScore={results.risk_score as RiskLevel | null | undefined}
                riskScoreValue={results.risk_score_value}
                source={source}
            />
        </div>
    );
}
