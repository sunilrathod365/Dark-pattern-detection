/**
 * GraphReport — three visualisations:
 *   1. Bar chart  — patterns per source (image / URL)
 *   2. Pie chart  — pattern-type distribution
 *   3. Risk level indicator (URL mode only)
 */

'use client';

import React, { useMemo } from 'react';
import {
    BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
    ResponsiveContainer, Cell,
    PieChart, Pie, Legend,
} from 'recharts';
import type { ImageResult, MultiAnalysisResponse, RiskLevel } from '@/lib/types';
import { formatPatternType } from '@/lib/utils';

interface GraphReportProps {
    results: ImageResult[];
    riskScore?: RiskLevel | null;
    riskScoreValue?: number | null;
    source?: string;
}

// ── Colour palettes ────────────────────────────────────────────────────────────

const BAR_COLORS = [
    '#6366f1', '#8b5cf6', '#ec4899', '#f59e0b',
    '#10b981', '#3b82f6', '#ef4444', '#14b8a6',
];

const PIE_COLORS = [
    '#6366f1', '#8b5cf6', '#ec4899', '#f59e0b',
    '#10b981', '#3b82f6', '#ef4444', '#14b8a6',
    '#f97316', '#06b6d4',
];

const SEVERITY_COLORS: Record<string, string> = {
    high: '#ef4444',
    medium: '#f59e0b',
    low: '#10b981',
    none: '#6b7280',
};

const RISK_CONFIG: Record<RiskLevel, { color: string; bg: string; border: string; icon: string; desc: string }> = {
    Low: { color: '#10b981', bg: 'bg-emerald-50 dark:bg-emerald-900/20', border: 'border-emerald-200 dark:border-emerald-700', icon: '🟢', desc: 'Few or minor dark patterns detected.' },
    Medium: { color: '#f59e0b', bg: 'bg-amber-50 dark:bg-amber-900/20', border: 'border-amber-200 dark:border-amber-700', icon: '🟡', desc: 'Moderate dark patterns — use with caution.' },
    High: { color: '#ef4444', bg: 'bg-red-50 dark:bg-red-900/20', border: 'border-red-200 dark:border-red-700', icon: '🔴', desc: 'Significant dark patterns — user manipulation likely.' },
    Critical: { color: '#7c3aed', bg: 'bg-purple-50 dark:bg-purple-900/20', border: 'border-purple-200 dark:border-purple-700', icon: '🚨', desc: 'Severe dark patterns — highly deceptive design.' },
};

// ── Custom tooltips ────────────────────────────────────────────────────────────

const BarTip = ({ active, payload, label }: any) => {
    if (!active || !payload?.length) return null;
    return (
        <div className="bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-xl shadow-xl p-3 text-sm">
            <p className="font-semibold text-gray-900 dark:text-white mb-1 max-w-[200px] truncate">{label}</p>
            <p className="text-indigo-600 font-bold">{payload[0].value} pattern{payload[0].value !== 1 ? 's' : ''}</p>
        </div>
    );
};

const PieTip = ({ active, payload }: any) => {
    if (!active || !payload?.length) return null;
    const d = payload[0];
    return (
        <div className="bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-xl shadow-xl p-3 text-sm">
            <p className="font-semibold text-gray-900 dark:text-white mb-1">{d.name}</p>
            <p style={{ color: d.payload.fill }} className="font-bold">{d.value} occurrence{d.value !== 1 ? 's' : ''}</p>
            <p className="text-gray-500 dark:text-gray-400 text-xs">{d.payload.percent}% of total</p>
        </div>
    );
};

// ── Risk Gauge ─────────────────────────────────────────────────────────────────

function RiskGauge({ label, value }: { label: RiskLevel; value: number }) {
    const cfg = RISK_CONFIG[label];
    return (
        <div className={`rounded-2xl border p-6 ${cfg.bg} ${cfg.border}`}>
            <div className="flex items-center justify-between mb-4">
                <div>
                    <h4 className="text-base font-semibold text-gray-900 dark:text-white">Risk Level</h4>
                    <p className="text-xs text-gray-500 dark:text-gray-400 mt-0.5">{cfg.desc}</p>
                </div>
                <div className="text-right">
                    <div className="text-4xl font-black" style={{ color: cfg.color }}>
                        {cfg.icon} {label}
                    </div>
                    <div className="text-sm font-semibold text-gray-500 dark:text-gray-400 mt-1">
                        Score: {value}/100
                    </div>
                </div>
            </div>

            {/* Progress bar */}
            <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-3 overflow-hidden">
                <div
                    className="h-3 rounded-full transition-all duration-700"
                    style={{ width: `${value}%`, backgroundColor: cfg.color }}
                />
            </div>

            {/* Scale labels */}
            <div className="flex justify-between text-xs text-gray-400 dark:text-gray-500 mt-1">
                <span>0 — Safe</span>
                <span>25 — Low</span>
                <span>50 — Medium</span>
                <span>75 — High</span>
                <span>100 — Critical</span>
            </div>
        </div>
    );
}

// ── Main component ─────────────────────────────────────────────────────────────

export default function GraphReport({ results, riskScore, riskScoreValue, source }: GraphReportProps) {

    // Chart 1 — patterns per source
    const barData = useMemo(() =>
        results.map((r, i) => ({
            name: r.image_name.length > 22 ? '…' + r.image_name.slice(-20) : r.image_name,
            fullName: r.image_name,
            count: r.total_patterns,
            colorIdx: i,
        })),
        [results]
    );

    // Chart 2 — pattern type distribution (pie)
    const pieData = useMemo(() => {
        const counts: Record<string, number> = {};
        for (const r of results) {
            for (const p of r.patterns) {
                counts[p.dark_pattern] = (counts[p.dark_pattern] || 0) + 1;
            }
        }
        const total = Object.values(counts).reduce((a, b) => a + b, 0);
        return Object.entries(counts)
            .map(([type, count]) => ({
                name: formatPatternType(type as any),
                rawType: type,
                value: count,
                percent: total > 0 ? Math.round((count / total) * 100) : 0,
            }))
            .sort((a, b) => b.value - a.value);
    }, [results]);

    const totalPatterns = results.reduce((s, r) => s + r.total_patterns, 0);
    const isUrl = source === 'url';

    return (
        <div className="w-full space-y-6">
            {/* Section header */}
            <div className="flex items-center gap-3">
                <span className="text-3xl">📊</span>
                <div>
                    <h3 className="text-xl font-bold text-gray-900 dark:text-white">Visual Report</h3>
                    <p className="text-sm text-gray-500 dark:text-gray-400">
                        {results.length} source{results.length !== 1 ? 's' : ''} analysed
                        {' '}•{' '}
                        {totalPatterns} total pattern{totalPatterns !== 1 ? 's' : ''}
                    </p>
                </div>
            </div>

            {/* ── Risk gauge (URL mode only) ── */}
            {isUrl && riskScore && riskScoreValue != null && (
                <RiskGauge label={riskScore} value={riskScoreValue} />
            )}

            {/* ── Chart 1: Patterns per source ── */}
            <div className="bg-white dark:bg-gray-800 rounded-2xl border border-gray-200 dark:border-gray-700 p-6 shadow-sm">
                <h4 className="text-base font-semibold text-gray-900 dark:text-white mb-1">
                    {isUrl ? 'Patterns Detected on Website' : 'Dark Patterns per Image'}
                </h4>
                <p className="text-xs text-gray-500 dark:text-gray-400 mb-5">
                    {isUrl
                        ? 'Total dark patterns found across the analysed URL'
                        : 'Number of dark patterns detected in each uploaded screenshot'}
                </p>

                {barData.length === 0 ? (
                    <p className="text-center text-gray-400 py-8">No data</p>
                ) : (
                    <ResponsiveContainer width="100%" height={240}>
                        <BarChart data={barData} margin={{ top: 5, right: 20, left: 0, bottom: 55 }} barCategoryGap="35%">
                            <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" vertical={false} />
                            <XAxis dataKey="name" tick={{ fontSize: 11, fill: '#6b7280' }} angle={-30} textAnchor="end" interval={0} />
                            <YAxis allowDecimals={false} tick={{ fontSize: 11, fill: '#6b7280' }}
                                label={{ value: 'Patterns', angle: -90, position: 'insideLeft', offset: 10, style: { fontSize: 11, fill: '#9ca3af' } }} />
                            <Tooltip content={<BarTip />} />
                            <Bar dataKey="count" radius={[6, 6, 0, 0]} maxBarSize={70}>
                                {barData.map((entry, i) => (
                                    <Cell key={i} fill={BAR_COLORS[entry.colorIdx % BAR_COLORS.length]} />
                                ))}
                            </Bar>
                        </BarChart>
                    </ResponsiveContainer>
                )}
            </div>

            {/* ── Chart 2: Pie — pattern type distribution ── */}
            <div className="bg-white dark:bg-gray-800 rounded-2xl border border-gray-200 dark:border-gray-700 p-6 shadow-sm">
                <h4 className="text-base font-semibold text-gray-900 dark:text-white mb-1">
                    Pattern Type Distribution
                </h4>
                <p className="text-xs text-gray-500 dark:text-gray-400 mb-5">
                    Breakdown of detected dark pattern categories
                </p>

                {pieData.length === 0 ? (
                    <div className="text-center py-10">
                        <div className="text-4xl mb-2">✅</div>
                        <p className="text-gray-500 dark:text-gray-400 text-sm">No dark patterns detected</p>
                    </div>
                ) : (
                    <div className="flex flex-col md:flex-row items-center gap-6">
                        {/* Pie */}
                        <div className="w-full md:w-1/2">
                            <ResponsiveContainer width="100%" height={260}>
                                <PieChart>
                                    <Pie
                                        data={pieData}
                                        cx="50%"
                                        cy="50%"
                                        innerRadius={60}
                                        outerRadius={100}
                                        paddingAngle={3}
                                        dataKey="value"
                                    >
                                        {pieData.map((_, i) => (
                                            <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />
                                        ))}
                                    </Pie>
                                    <Tooltip content={<PieTip />} />
                                </PieChart>
                            </ResponsiveContainer>
                        </div>

                        {/* Legend table */}
                        <div className="w-full md:w-1/2 space-y-2">
                            {pieData.map((entry, i) => (
                                <div key={i} className="flex items-center justify-between text-sm">
                                    <div className="flex items-center gap-2">
                                        <span
                                            className="inline-block w-3 h-3 rounded-sm flex-shrink-0"
                                            style={{ backgroundColor: PIE_COLORS[i % PIE_COLORS.length] }}
                                        />
                                        <span className="text-gray-700 dark:text-gray-300 font-medium">{entry.name}</span>
                                    </div>
                                    <div className="flex items-center gap-3">
                                        <span className="text-gray-500 dark:text-gray-400 text-xs">{entry.percent}%</span>
                                        <span className="font-bold text-gray-900 dark:text-white w-5 text-right">{entry.value}</span>
                                    </div>
                                </div>
                            ))}
                        </div>
                    </div>
                )}
            </div>

            {/* ── Severity legend ── */}
            <div className="flex flex-wrap gap-4 justify-center">
                {[
                    { label: 'High Severity', color: SEVERITY_COLORS.high },
                    { label: 'Medium Severity', color: SEVERITY_COLORS.medium },
                    { label: 'Low Severity', color: SEVERITY_COLORS.low },
                ].map(({ label, color }) => (
                    <div key={label} className="flex items-center gap-1.5 text-xs text-gray-600 dark:text-gray-400">
                        <span className="inline-block w-3 h-3 rounded-sm" style={{ backgroundColor: color }} />
                        {label}
                    </div>
                ))}
            </div>
        </div>
    );
}
