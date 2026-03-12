/**
 * Landing page for Dark Pattern Detection application
 */

'use client';

import React from 'react';
import Link from 'next/link';
import Button from '@/components/ui/Button';
import Card from '@/components/ui/Card';

export default function Home() {
    return (
        <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50 dark:from-gray-900 dark:via-gray-800 dark:to-gray-900">
            {/* Header */}
            <header className="container mx-auto px-4 py-6">
                <nav className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                        <span className="text-3xl">🔍</span>
                        <h1 className="text-2xl font-bold text-gray-900 dark:text-white">
                            Dark Pattern Detector
                        </h1>
                    </div>
                    <Link href="/analyze">
                        <Button>Start Analysis</Button>
                    </Link>
                </nav>
            </header>

            {/* Hero Section */}
            <main className="container mx-auto px-4 py-16">
                <div className="text-center mb-16 animate-fade-in">
                    <h2 className="text-5xl md:text-6xl font-bold text-gray-900 dark:text-white mb-6">
                        Detect Deceptive Design
                        <br />
                        <span className="bg-gradient-to-r from-primary-600 to-purple-600 bg-clip-text text-transparent">
                            Using AI
                        </span>
                    </h2>
                    <p className="text-xl text-gray-600 dark:text-gray-300 mb-8 max-w-3xl mx-auto">
                        Identify manipulative UI/UX patterns in websites and applications using
                        state-of-the-art Computer Vision and Natural Language Processing
                    </p>
                    <div className="flex gap-4 justify-center">
                        <Link href="/analyze">
                            <Button size="lg">
                                Get Started →
                            </Button>
                        </Link>
                        <a href="#features">
                            <Button variant="outline" size="lg">
                                Learn More
                            </Button>
                        </a>
                    </div>
                </div>

                {/* Features Section */}
                <div id="features" className="grid grid-cols-1 md:grid-cols-3 gap-8 mb-16">
                    <Card hover className="text-center">
                        <div className="text-5xl mb-4">🤖</div>
                        <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-3">
                            AI-Powered Detection
                        </h3>
                        <p className="text-gray-600 dark:text-gray-400">
                            Uses YOLOv8 for UI element detection and BERT for text analysis to
                            identify dark patterns with high accuracy
                        </p>
                    </Card>

                    <Card hover className="text-center">
                        <div className="text-5xl mb-4">📊</div>
                        <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-3">
                            Detailed Analysis
                        </h3>
                        <p className="text-gray-600 dark:text-gray-400">
                            Get comprehensive reports with confidence scores, severity levels,
                            and human-readable explanations for each detection
                        </p>
                    </Card>

                    <Card hover className="text-center">
                        <div className="text-5xl mb-4">⚡</div>
                        <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-3">
                            Real-Time Results
                        </h3>
                        <p className="text-gray-600 dark:text-gray-400">
                            Upload screenshots or enter URLs to get instant analysis results
                            with visual annotations and pattern breakdowns
                        </p>
                    </Card>
                </div>

                {/* Dark Pattern Types */}
                <div className="mb-16">
                    <h3 className="text-3xl font-bold text-center text-gray-900 dark:text-white mb-8">
                        Detected Pattern Types
                    </h3>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                        {[
                            { icon: '😔', name: 'Confirmshaming', severity: 'high' },
                            { icon: '🔒', name: 'Forced Action', severity: 'high' },
                            { icon: '⏰', name: 'Scarcity', severity: 'medium' },
                            { icon: '⚡', name: 'Urgency', severity: 'medium' },
                            { icon: '💰', name: 'Hidden Costs', severity: 'high' },
                            { icon: '🎯', name: 'Misdirection', severity: 'medium' },
                            { icon: '☑️', name: 'Preselection', severity: 'low' },
                            { icon: '🪤', name: 'Roach Motel', severity: 'high' },
                        ].map((pattern) => (
                            <div
                                key={pattern.name}
                                className="bg-white dark:bg-gray-800 rounded-lg p-4 text-center shadow-md hover:shadow-xl transition-shadow"
                            >
                                <div className="text-3xl mb-2">{pattern.icon}</div>
                                <div className="text-sm font-semibold text-gray-900 dark:text-white">
                                    {pattern.name}
                                </div>
                                <div className={`text-xs mt-1 ${pattern.severity === 'high' ? 'text-danger-600' :
                                        pattern.severity === 'medium' ? 'text-warning-600' :
                                            'text-yellow-600'
                                    }`}>
                                    {pattern.severity.toUpperCase()}
                                </div>
                            </div>
                        ))}
                    </div>
                </div>

                {/* CTA Section */}
                <div className="text-center bg-gradient-to-r from-primary-600 to-purple-600 rounded-2xl p-12 text-white">
                    <h3 className="text-3xl font-bold mb-4">
                        Ready to Analyze Your UI?
                    </h3>
                    <p className="text-lg mb-6 opacity-90">
                        Upload a screenshot or enter a URL to get started
                    </p>
                    <Link href="/analyze">
                        <Button variant="outline" size="lg" className="bg-white text-primary-600 hover:bg-gray-100">
                            Start Free Analysis
                        </Button>
                    </Link>
                </div>
            </main>

            {/* Footer */}
            <footer className="container mx-auto px-4 py-8 mt-16 border-t border-gray-200 dark:border-gray-700">
                <div className="text-center text-gray-600 dark:text-gray-400">
                    <p className="mb-2">
                        Dark Pattern Detection System • B.Tech Major Project
                    </p>
                    <p className="text-sm">
                        Powered by YOLOv8, BERT, and FastAPI
                    </p>
                </div>
            </footer>
        </div>
    );
}
