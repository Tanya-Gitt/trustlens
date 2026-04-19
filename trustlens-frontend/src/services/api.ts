import axios, { AxiosError } from 'axios';

const API_BASE = import.meta.env.VITE_API_URL || 'https://trustlens-production-70bc.up.railway.app';

const client = axios.create({
    baseURL: API_BASE,
    timeout: 20000,
});

client.interceptors.response.use(
    (res) => res,
    (err: AxiosError) => {
        const status = err.response?.status;
        if (status === 400) return Promise.reject(new Error('Invalid domain format'));
        if (status === 429) return Promise.reject(new Error('Rate limit reached — try again later'));
        if (status && status >= 500) return Promise.reject(new Error('Server error — try again later'));
        if (err.code === 'ECONNABORTED') return Promise.reject(new Error('Request timed out'));
        return Promise.reject(err);
    }
);

export interface AnalysisResponse {
    trust_score: number;
    trust_level: string;
    summary: string;
    year: number | null;
    what_went_wrong: string;
    data_exposed: string[];
    advice: string[];
    confidence: string;
    explainability: string;
    data_source: string;
    deduction_breakdown: Array<{ reason: string; points: number; details: string[]; verified: boolean }>;
    starting_score: number;
    total_deductions: number;
    scoring_model: string;
    has_verified_data: boolean;
    data_source: 'verified_database' | 'hibp_api' | 'web_search' | 'none';
    timestamp: string;
    company_name?: string;
    industry?: string;
    additional_notes?: string;
    important_note?: string;
}

export const trustLensAPI = {
    health: () => client.get('/health'),
    analyze: (domain: string) => client.get<AnalysisResponse>(`/analyze/${domain}`),
    stats: () => client.get('/stats'),
    companies: () => client.get('/companies'),
};
