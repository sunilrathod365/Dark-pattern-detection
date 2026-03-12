/**
 * Pattern Card component for displaying individual dark pattern detections
 */

'use client';

import React from 'react';
import Card from './ui/Card';
import Badge from './ui/Badge';
import type { DarkPatternDetection } from '@/lib/types';
import {
    formatPatternType,
    formatConfidence,
    getPatternIcon,
    truncateText,
} from '@/lib/utils';

interface PatternCardProps {
    detection: DarkPatternDetection;
}

export default function PatternCard({ detection }: PatternCardProps) {
    const icon = getPatternIcon(detection.dark_pattern);
    const patternName = formatPatternType(detection.dark_pattern);
    const confidence = formatConfidence(detection.confidence);

    return (
        <Card className="hover:shadow-xl transition-shadow duration-300">
            <div className="flex items-start justify-between mb-3">
                <div className="flex items-center gap-3">
                    <span className="text-3xl">{icon}</span>
                    <div>
                        <h3 className="text-lg font-semibold text-gray-900 dark:text-white">
                            {patternName}
                        </h3>
                        <p className="text-sm text-gray-500 dark:text-gray-400">
                            {detection.ui_element}
                        </p>
                    </div>
                </div>
                <Badge severity={detection.severity === 'none' ? 'low' : detection.severity}>
                    {detection.severity.toUpperCase()}
                </Badge>
            </div>

            <p className="text-gray-700 dark:text-gray-300 mb-4">
                {detection.description}
            </p>

            {detection.extracted_text && (
                <div className="bg-gray-50 dark:bg-gray-700 rounded-lg p-3 mb-3">
                    <p className="text-xs font-semibold text-gray-600 dark:text-gray-400 mb-1">
                        EXTRACTED TEXT
                    </p>
                    <p className="text-sm text-gray-800 dark:text-gray-200 italic">
                        "{truncateText(detection.extracted_text, 150)}"
                    </p>
                </div>
            )}

            <div className="flex items-center justify-between pt-3 border-t border-gray-200 dark:border-gray-700">
                <div className="flex items-center gap-2">
                    <span className="text-xs font-medium text-gray-600 dark:text-gray-400">
                        Confidence:
                    </span>
                    <div className="flex-1 bg-gray-200 dark:bg-gray-700 rounded-full h-2 w-24">
                        <div
                            className="bg-primary-600 h-2 rounded-full transition-all duration-300"
                            style={{ width: `${detection.confidence * 100}%` }}
                        />
                    </div>
                    <span className="text-xs font-semibold text-gray-700 dark:text-gray-300">
                        {confidence}
                    </span>
                </div>
            </div>

            <div className="mt-2 text-xs text-gray-500 dark:text-gray-400">
                Location: ({detection.location.x}, {detection.location.y}) •{' '}
                {detection.location.width}×{detection.location.height}px
            </div>
        </Card>
    );
}
