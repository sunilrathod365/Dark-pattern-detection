/**
 * Utility functions for the application.
 */

import type { DarkPatternType, SeverityLevel } from './types';

/**
 * Format dark pattern type for display
 */
export function formatPatternType(type: DarkPatternType): string {
    const formatted: Record<DarkPatternType, string> = {
        confirmshaming: 'Confirmshaming',
        forced_action: 'Forced Action',
        misdirection: 'Misdirection',
        scarcity: 'Scarcity',
        urgency: 'Urgency',
        hidden_costs: 'Hidden Costs',
        preselection: 'Preselection',
        roach_motel: 'Roach Motel',
        none: 'None',
    };

    return formatted[type] || type;
}

/**
 * Get color class for severity level
 */
export function getSeverityColor(severity: SeverityLevel): string {
    const colors: Record<SeverityLevel, string> = {
        high: 'bg-danger-500 text-white',
        medium: 'bg-warning-500 text-white',
        low: 'bg-yellow-400 text-gray-900',
        none: 'bg-gray-400 text-white',
    };

    return colors[severity] || colors.none;
}

/**
 * Get border color for severity level
 */
export function getSeverityBorderColor(severity: SeverityLevel): string {
    const colors: Record<SeverityLevel, string> = {
        high: 'border-danger-500',
        medium: 'border-warning-500',
        low: 'border-yellow-400',
        none: 'border-gray-400',
    };

    return colors[severity] || colors.none;
}

/**
 * Format confidence score as percentage
 */
export function formatConfidence(confidence: number): string {
    return `${(confidence * 100).toFixed(1)}%`;
}

/**
 * Format processing time
 */
export function formatProcessingTime(seconds: number): string {
    if (seconds < 1) {
        return `${(seconds * 1000).toFixed(0)}ms`;
    }
    return `${seconds.toFixed(2)}s`;
}

/**
 * Validate URL format
 */
export function isValidURL(url: string): boolean {
    try {
        const urlObj = new URL(url);
        return urlObj.protocol === 'http:' || urlObj.protocol === 'https:';
    } catch {
        return false;
    }
}

/**
 * Validate image file
 */
export function isValidImageFile(file: File): boolean {
    const validTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp'];
    const maxSize = 10 * 1024 * 1024; // 10MB

    return validTypes.includes(file.type) && file.size <= maxSize;
}

/**
 * Get file size in human-readable format
 */
export function formatFileSize(bytes: number): string {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

/**
 * Truncate text to specified length
 */
export function truncateText(text: string, maxLength: number = 100): string {
    if (text.length <= maxLength) return text;
    return text.substring(0, maxLength) + '...';
}

/**
 * Get pattern icon emoji
 */
export function getPatternIcon(type: DarkPatternType): string {
    const icons: Record<DarkPatternType, string> = {
        confirmshaming: '😔',
        forced_action: '🔒',
        misdirection: '🎯',
        scarcity: '⏰',
        urgency: '⚡',
        hidden_costs: '💰',
        preselection: '☑️',
        roach_motel: '🪤',
        none: '✅',
    };

    return icons[type] || '❓';
}
