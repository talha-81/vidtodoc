export interface VideoJob {
    id: string;
    youtube_url: string;
    status: JobStatus;
    created_at: string;
    video_title?: string;
    thumbnail_url?: string;
    error?: string;
}

export type JobStatus =
    | 'pending'
    | 'downloading'
    | 'transcribing'
    | 'structuring'
    | 'generating'
    | 'completed'
    | 'failed';

export interface JobStatusResponse {
    job_id: string;
    status: JobStatus;
    progress?: number;
    message?: string;
    error?: string;
    video_title?: string;
    created_at?: string;
    completed_at?: string;
}

// Tutorial data types
export interface TutorialStep {
    step_number: number;
    timestamp: string; // HH:MM:SS format from database
    timestamp_seconds: number; // numeric seconds for calculations
    title: string;
    description: string;
    image_path?: string;
}

export interface TutorialData {
    title: string;
    description: string;
    summary: string;
    transcript: string;
    total_steps: number;
    steps: TutorialStep[];
}

export interface UserStats {
    total_tutorials: number;
    processing_count: number;
    failed_count: number;
    total_duration_minutes: number;
    time_saved_hours: number;
    tokens_used?: number;
}

export interface JobHistoryItem extends JobStatusResponse {
    thumbnail_url?: string;
}

export interface PaginatedResponse<T> {
    items: T[];
    total: number;
    page: number;
    size: number;
    pages: number;
}
export interface UsagePoint {
    date: string;
    count: number;
}

export interface QuotaData {
    total: number;
    used: number;
    remaining: number;
    reset_date: string;
    is_unlimited?: boolean;
}

export interface AnalyticsData {
    usage_trends: UsagePoint[];
    activity_distribution: { name: string; value: number }[];
    is_unlimited?: boolean;
    quotas: {
        tutorials: QuotaData;
        tokens: QuotaData;
        duration_minutes: QuotaData;
    };
}
