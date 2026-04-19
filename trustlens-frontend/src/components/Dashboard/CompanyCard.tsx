import React from 'react';
import { AlertTriangle, ChevronRight } from 'lucide-react';

interface CompanyCardProps {
    company: {
        name: string;
        score: number;
        breaches: number;
        users: string;
        risk: string;
    };
    onClick: () => void;
}

const CompanyCard: React.FC<CompanyCardProps> = ({ company, onClick }) => {
    const risk = company.risk;
    const isCritical = risk.includes('CRITICAL');
    const isHigh = !isCritical && risk.includes('HIGH');
    const isModerate = risk.includes('MODERATE');
    const isLow = !isModerate && risk.includes('LOW');

    const riskBadge = isCritical ? 'bg-red-900 text-white'
        : isHigh ? 'bg-red-500 text-white'
        : isModerate ? 'bg-yellow-500 text-white'
        : isLow ? 'bg-green-500 text-white'
        : 'bg-emerald-800 text-white';

    const barColor = isCritical ? 'bg-red-900'
        : isHigh ? 'bg-red-500'
        : isModerate ? 'bg-yellow-500'
        : isLow ? 'bg-green-500'
        : 'bg-emerald-800';

    return (
        <div
            onClick={onClick}
            className="bg-white rounded-xl shadow-sm border hover:shadow-md transition-shadow cursor-pointer p-6"
        >
            <div className="flex items-start justify-between mb-4">
                <div className="flex items-center space-x-3">
                    <AlertTriangle className="text-red-500" size={20} />
                    <h3 className="font-bold text-lg">{company.name}</h3>
                </div>
                <span className={`px-3 py-1 rounded-full text-xs font-semibold ${riskBadge}`}>
                    {company.risk} RISK
                </span>
            </div>

            <div className="mb-4">
                <div className="flex items-baseline space-x-2">
                    <span className="text-3xl font-bold text-gray-900">{company.score}</span>
                    <span className="text-gray-500">/100 trust score</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2 mt-2">
                    <div
                        className={`${barColor} h-2 rounded-full`}
                        style={{ width: `${Math.min(company.score, 100)}%` }}
                    />
                </div>
            </div>

            <div className="flex justify-between text-sm text-gray-600">
                <div>
                    <div className="font-semibold">{company.breaches}</div>
                    <div>breaches</div>
                </div>
                <div>
                    <div className="font-semibold">{company.users}</div>
                    <div>users affected</div>
                </div>
                <div className="flex items-center text-blue-600">
                    <span>Analyze</span>
                    <ChevronRight size={16} />
                </div>
            </div>
        </div>
    );
};

export default CompanyCard;
