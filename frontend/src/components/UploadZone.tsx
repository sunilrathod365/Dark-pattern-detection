/**
 * Upload Zone component for drag-and-drop file uploads (supports multiple files)
 */

'use client';

import React, { useCallback, useState } from 'react';
import { isValidImageFile, formatFileSize } from '@/lib/utils';

interface UploadZoneProps {
    onFilesSelect: (files: File[]) => void;
    disabled?: boolean;
}

export default function UploadZone({ onFilesSelect, disabled = false }: UploadZoneProps) {
    const [isDragging, setIsDragging] = useState(false);
    const [error, setError] = useState<string>('');
    const [selectedFiles, setSelectedFiles] = useState<File[]>([]);

    const validateAndSelect = useCallback((fileList: FileList | File[]) => {
        const files = Array.from(fileList);
        const valid: File[] = [];
        const invalid: string[] = [];

        for (const file of files) {
            if (isValidImageFile(file)) {
                valid.push(file);
            } else {
                invalid.push(file.name);
            }
        }

        if (invalid.length > 0) {
            setError(`Invalid file(s): ${invalid.join(', ')}. Only JPG, PNG, WEBP under 10MB allowed.`);
        } else {
            setError('');
        }

        if (valid.length > 0) {
            setSelectedFiles(valid);
            onFilesSelect(valid);
        }
    }, [onFilesSelect]);

    const handleDrag = useCallback((e: React.DragEvent) => {
        e.preventDefault();
        e.stopPropagation();
    }, []);

    const handleDragIn = useCallback((e: React.DragEvent) => {
        e.preventDefault();
        e.stopPropagation();
        if (e.dataTransfer.items && e.dataTransfer.items.length > 0) {
            setIsDragging(true);
        }
    }, []);

    const handleDragOut = useCallback((e: React.DragEvent) => {
        e.preventDefault();
        e.stopPropagation();
        setIsDragging(false);
    }, []);

    const handleDrop = useCallback((e: React.DragEvent) => {
        e.preventDefault();
        e.stopPropagation();
        setIsDragging(false);
        setError('');
        if (disabled) return;
        if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
            validateAndSelect(e.dataTransfer.files);
        }
    }, [validateAndSelect, disabled]);

    const handleFileInput = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
        setError('');
        if (e.target.files && e.target.files.length > 0) {
            validateAndSelect(e.target.files);
        }
        // Reset input so the same files can be re-selected
        e.target.value = '';
    }, [validateAndSelect]);

    return (
        <div className="w-full">
            <div
                onDragEnter={handleDragIn}
                onDragLeave={handleDragOut}
                onDragOver={handleDrag}
                onDrop={handleDrop}
                className={`
          relative border-2 border-dashed rounded-xl p-10
          transition-all duration-200 cursor-pointer
          ${isDragging
                        ? 'border-primary-500 bg-primary-50 dark:bg-primary-900/20'
                        : 'border-gray-300 dark:border-gray-600 hover:border-primary-400'
                    }
          ${disabled ? 'opacity-50 cursor-not-allowed' : ''}
          ${error ? 'border-danger-500' : ''}
        `}
            >
                <input
                    type="file"
                    accept="image/jpeg,image/jpg,image/png,image/webp"
                    onChange={handleFileInput}
                    disabled={disabled}
                    multiple
                    className="absolute inset-0 w-full h-full opacity-0 cursor-pointer disabled:cursor-not-allowed"
                />

                <div className="flex flex-col items-center justify-center text-center">
                    <svg
                        className="w-14 h-14 mb-4 text-gray-400"
                        fill="none"
                        stroke="currentColor"
                        viewBox="0 0 24 24"
                    >
                        <path
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            strokeWidth={2}
                            d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
                        />
                    </svg>

                    <p className="text-lg font-medium text-gray-700 dark:text-gray-300 mb-1">
                        {isDragging ? 'Drop your images here' : 'Drag & drop images here'}
                    </p>
                    <p className="text-sm text-gray-500 dark:text-gray-400 mb-3">
                        or click to browse — <span className="font-semibold text-primary-600">multiple files supported</span>
                    </p>
                    <p className="text-xs text-gray-400 dark:text-gray-500">
                        Supported: JPG, PNG, WEBP (max 10MB each)
                    </p>
                </div>
            </div>

            {/* Error message */}
            {error && (
                <p className="mt-2 text-sm text-danger-600">{error}</p>
            )}

            {/* Selected files preview */}
            {selectedFiles.length > 0 && (
                <div className="mt-4 space-y-2">
                    <p className="text-sm font-semibold text-gray-700 dark:text-gray-300">
                        {selectedFiles.length} file{selectedFiles.length > 1 ? 's' : ''} selected:
                    </p>
                    <div className="flex flex-wrap gap-2">
                        {selectedFiles.map((file, idx) => (
                            <div
                                key={idx}
                                className="flex items-center gap-2 bg-primary-50 dark:bg-primary-900/30 border border-primary-200 dark:border-primary-700 rounded-lg px-3 py-1.5 text-sm"
                            >
                                <span className="text-base">🖼️</span>
                                <span className="text-gray-800 dark:text-gray-200 font-medium truncate max-w-[160px]">
                                    {file.name}
                                </span>
                                <span className="text-gray-500 dark:text-gray-400 text-xs">
                                    {formatFileSize(file.size)}
                                </span>
                            </div>
                        ))}
                    </div>
                </div>
            )}
        </div>
    );
}
