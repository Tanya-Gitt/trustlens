export interface Breach {
    citation?: string;
    details: string[];
    points: number;
    reason: string;
    source: string;
    verified: boolean;
    year?: number;
}

export interface Company {
    company_name: string;
    domain: string;
    historical_risk_score: number;
    breach_count: number;
    total_users_affected: number;
    industry: string;
    risk_level: string;
    first_breach_year: number;
    last_breach_year: number;
}

export interface AnalysisResult {
    company_name: string;
    trust_score: number;
    trust_level: string;
    confidence: string;
    data_exposed: string[];
    deduction_breakdown: Breach[];
    advice: string[];
    summary: string;
    explainability?: string;
    additional_notes?: string;
    data_source: string;
    has_verified_data: boolean;
    scoring_model: string;
    starting_score: number;
    total_deductions: number;
    timestamp: string;
    what_went_wrong: string;
    year?: number;
}

export interface StatsData {
    data_coverage: {
        companies_by_industry: Record<string, number>;
        total_companies_with_verified_data: number;
        total_verified_breaches: number;
    };
    largest_breaches: Array<{
        company: string;
        name: string;
        severity: string;
        users_affected: number;
        year: number;
    }>;
    system_status: {
        hibp_integration: string;
        per_breach_cap: number;
        principles: string[];
        scoring_model: string;
        total_deduction_cap: number;
    };
}

export interface CompaniesResponse {
    companies: Company[];
    total_companies: number;
}
