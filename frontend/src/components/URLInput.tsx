/**
 * URL Input component — lets users enter a website URL for dark-pattern analysis.
 * Shows example URLs, validates format, and displays the analysis pipeline steps.
 */

'use client';

import React, { useState } from 'react';
import { isValidURL } from '@/lib/utils';

interface URLInputProps {
    onSubmit: (url: string) => void;
    isLoading?: boolean;
    disabled?: boolean;
}

const EXAMPLE_URLS = [
    'https://amazon.com',
    'https://booking.com',
    'https://linkedin.com',
    'https://netflix.com',
];

const PIPELINE_STEPS = [
    { icon: '🌐', label: 'Fetch page HTML' },
    { icon: '📝', label: 'Extract text (BeautifulSoup)' },
    { icon: '🤖', label: 'YOLOv8 visual detection' },
    { icon: '🧠', label: 'BERT NLP classification' },
    { icon: '⚖️', label: 'Risk scoring' },
];

export default function URLInput({ onSubmit, isLoading = false, disabled = false }: URLInputProps) {
    const [url, setUrl] = useState('');
    const [error, setError] = useState('');

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        setError('');
        const trimmed = url.trim();

        if (!trimmed) {
            setError('Please enter a URL');
            return;
        }
        if (!isValidURL(trimmed)) {
            setError('Please enter a valid URL starting with http:// or https://');
            return;
        }
        onSubmit(trimmed);
    };

    const handleExample = (exUrl: string) => {
        setUrl(exUrl);
        setError('');
    };

    return (
        <div className="w-full space-y-5">
            {/* Input row */}
            <form onSubmit={handleSubmit} className="w-full">
                <div className="flex gap-3">
                    <div className="flex-1 relative">
                        <span className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400 text-lg pointer-events-none">
                            🌐
                        </span>
                        <input
                            type="url"
                            placeholder="https://example.com"
                            value={url}
                            onChange={(e) => { setUrl(e.target.value); setError(''); }}
                            disabled={disabled || isLoading}
                            className={`
                                w-full pl-10 pr-4 py-3 rounded-xl border text-sm
                                bg-white dark:bg-gray-900
                                text-gray-900 dark:text-white
                                placeholder-gray-400 dark:placeholder-gray-500
                                transition-all duration-200
                                focus:outline-none focus:ring-2 focus:ring-indigo-500
                                disabled:opacity-50 disabled:cursor-not-allowed
                                ${error
                                    ? 'border-red-400 dark:border-red-500'
                                    : 'border-gray-300 dark:border-gray-600 hover:border-indigo-400'
                                }
                            `}
                        />
                    </div>
                    <button
                        type="submit"
                        disabled={disabled || isLoading || !url.trim()}
                        className="
                            px-6 py-3 rounded-xl font-semibold text-sm
                            bg-indigo-600 hover:bg-indigo-700 active:bg-indigo-800
                            text-white shadow-md hover:shadow-lg
                            transition-all duration-200
                            disabled:opacity-50 disabled:cursor-not-allowed
                            flex items-center gap-2 whitespace-nowrap
                        "
                    >
                        {isLoading ? (
                            <>
                                <span className="inline-block w-4 h-4 border-2 border-white/40 border-t-white rounded-full animate-spin" />
                                Analyzing…
                            </>
                        ) : (
                            <>🔍 Analyze URL</>
                        )}
                    </button>
                </div>

                {error && (
                    <p className="mt-2 text-sm text-red-500 dark:text-red-400 flex items-center gap-1">
                        <span>⚠️</span> {error}
                    </p>
                )}
            </form>

            {/* Example URLs */}
            <div>
                <p className="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wide mb-2">
                    Try an example:
                </p>
                <div className="flex flex-wrap gap-2">
                    {EXAMPLE_URLS.map((ex) => (
                        <button
                            key={ex}
                            type="button"
                            onClick={() => handleExample(ex)}
                            disabled={isLoading || disabled}
                            className="
                                px-3 py-1.5 rounded-lg text-xs font-medium
                                bg-gray-100 dark:bg-gray-700
                                text-gray-700 dark:text-gray-300
                                hover:bg-indigo-50 dark:hover:bg-indigo-900/30
                                hover:text-indigo-700 dark:hover:text-indigo-300
                                border border-gray-200 dark:border-gray-600
                                hover:border-indigo-300 dark:hover:border-indigo-600
                                transition-all duration-150
                                disabled:opacity-40 disabled:cursor-not-allowed
                            "
                        >
                            {ex.replace('https://', '')}
                        </button>
                    ))}
                </div>
            </div>

            {/* Pipeline steps */}
            <div className="bg-gray-50 dark:bg-gray-800/60 rounded-xl p-4 border border-gray-200 dark:border-gray-700">
                <p className="text-xs font-semibold text-gray-500 dark:text-gray-400 uppercase tracking-wide mb-3">
                    Analysis Pipeline
                </p>
                <div className="flex flex-wrap gap-x-6 gap-y-2">
                    {PIPELINE_STEPS.map((step, i) => (
                        <div key={i} className="flex items-center gap-1.5 text-xs text-gray-600 dark:text-gray-400">
                            <span>{step.icon}</span>
                            <span>{step.label}</span>
                            {i < PIPELINE_STEPS.length - 1 && (
                                <span className="text-gray-300 dark:text-gray-600 ml-2">→</span>
                            )}
                        </div>
                    ))}
                </div>
            </div>
        </div>
    );
}
