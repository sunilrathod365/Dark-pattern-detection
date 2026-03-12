/**
 * TypeScript type definitions for the Dark Pattern Detection application.
 */

export interface BoundingBox {
    x: number;
    y: number;
    width: number;
    height: number;
}

export type DarkPatternType =
    | 'confirmshaming'
    | 'forced_action'
    | 'misdirection'
    | 'scarcity'
    | 'urgency'
    | 'hidden_costs'
    | 'preselection'
    | 'roach_motel'
    | 'none';

export type SeverityLevel = 'high' | 'medium' | 'low' | 'none';

export type RiskLevel = 'Low' | 'Medium' | 'High' | 'Critical';

export interface DarkPatternDetection {
    dark_pattern: DarkPatternType;
    confidence: number;
    ui_element: string;
    description: string;
    location: BoundingBox;
    extracted_text?: string;
    severity: SeverityLevel;
}

/** Single-image / single-URL result inside a multi-result response */
export interface ImageResult {
    image_name: string;
    total_patterns: number;
    patterns: DarkPatternDetection[];
}

/** Unified analysis response for both upload and URL modes */
export interface MultiAnalysisResponse {
    success: boolean;
    /** "upload" | "url" */
    source: string;
    total_images: number;
    results: ImageResult[];
    processing_time: number;
    // URL-only fields (null for upload mode)
    url?: string | null;
    domain?: string | null;
    page_title?: string | null;
    risk_score?: RiskLevel | null;
    risk_score_value?: number | null;
    extracted_text_preview?: string | null;
}

export interface HealthResponse {
    status: string;
    version: string;
    models_loaded: boolean;
}

export interface ErrorResponse {
    success: false;
    error: string;
    detail?: string;
}

export interface PatternInfo {
    name: string;
    description: string;
    severity: SeverityLevel;
    examples?: string[];
}

export interface PatternsResponse {
    patterns: Record<DarkPatternType, PatternInfo>;
}
