/**
 * Dashboard component for displaying pattern statistics
 */

'use client';

import React from 'react';
import Card from './ui/Card';
import type { DarkPatternType } from '@/lib/types';
import { formatPatternType, getPatternIcon } from '@/lib/utils';

interface DashboardProps {
    patternCounts: Record<DarkPatternType, number>;
    totalAnalyses: number;
}

export default function Dashboard({ patternCounts, totalAnalyses }: DashboardProps) {
    const sortedPatterns = Object.entries(patternCounts)
        .filter(([type]) => type !== 'none')
        .sort(([, a], [, b]) => b - a);

    return (
        <div className="w-full">
            <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-6">
                Pattern Statistics
            </h2>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
                <Card className="text-center">
                    <div className="text-4xl font-bold text-primary-600 mb-2">
                        {totalAnalyses}
                    </div>
                    <div className="text-sm text-gray-600 dark:text-gray-400">
                        Total Analyses
                    </div>
                </Card>

                <Card className="text-center">
                    <div className="text-4xl font-bold text-danger-600 mb-2">
                        {Object.values(patternCounts).reduce((a, b) => a + b, 0)}
                    </div>
                    <div className="text-sm text-gray-600 dark:text-gray-400">
                        Patterns Detected
                    </div>
                </Card>

                <Card className="text-center">
                    <div className="text-4xl font-bold text-warning-600 mb-2">
                        {sortedPatterns.length}
                    </div>
                    <div className="text-sm text-gray-600 dark:text-gray-400">
                        Pattern Types
                    </div>
                </Card>

                <Card className="text-center">
                    <div className="text-4xl font-bold text-green-600 mb-2">
                        {sortedPatterns.length > 0
                            ? formatPatternType(sortedPatterns[0][0] as DarkPatternType)
                            : 'N/A'}
                    </div>
                    <div className="text-sm text-gray-600 dark:text-gray-400">
                        Most Common
                    </div>
                </Card>
            </div>

            <Card>
                <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">
                    Pattern Distribution
                </h3>
                <div className="space-y-3">
                    {sortedPatterns.map(([type, count]) => {
                        const patternType = type as DarkPatternType;
                        const percentage =
                            totalAnalyses > 0 ? (count / totalAnalyses) * 100 : 0;

                        return (
                            <div key={type}>
                                <div className="flex items-center justify-between mb-1">
                                    <div className="flex items-center gap-2">
                                        <span className="text-xl">{getPatternIcon(patternType)}</span>
                                        <span className="text-sm font-medium text-gray-700 dark:text-gray-300">
                                            {formatPatternType(patternType)}
                                        </span>
                                    </div>
                                    <span className="text-sm font-semibold text-gray-900 dark:text-white">
                                        {count} ({percentage.toFixed(1)}%)
                                    </span>
                                </div>
                                <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-2">
                                    <div
                                        className="bg-primary-600 h-2 rounded-full transition-all duration-300"
                                        style={{ width: `${percentage}%` }}
                                    />
                                </div>
                            </div>
                        );
                    })}
                </div>
            </Card>
        </div>
    );
}
