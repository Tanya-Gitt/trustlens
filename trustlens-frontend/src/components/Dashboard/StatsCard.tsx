import React from 'react';
import type { LucideIcon } from 'lucide-react';

interface StatsCardProps {
    value: string | number;
    label: string;
    icon: LucideIcon;
    color: 'blue' | 'red' | 'green' | 'yellow';
}

const colorMap = {
    blue:   { card: 'bg-blue-50 border-blue-100',   text: 'text-blue-600',   icon: 'bg-blue-100 text-blue-600' },
    red:    { card: 'bg-red-50 border-red-100',     text: 'text-red-500',    icon: 'bg-red-100 text-red-500' },
    green:  { card: 'bg-green-50 border-green-100', text: 'text-green-600',  icon: 'bg-green-100 text-green-600' },
    yellow: { card: 'bg-yellow-50 border-yellow-100', text: 'text-yellow-600', icon: 'bg-yellow-100 text-yellow-600' },
};

const StatsCard: React.FC<StatsCardProps> = ({ value, label, icon: Icon, color }) => {
    const c = colorMap[color];

    return (
        <div className={`${c.card} border rounded-xl p-6`}>
            <div className="flex items-center justify-between">
                <div>
                    <div className={`text-3xl font-bold ${c.text}`}>{value}</div>
                    <div className="text-sm text-gray-600 mt-1">{label}</div>
                </div>
                <div className={`p-3 rounded-full ${c.icon}`}>
                    <Icon size={24} />
                </div>
            </div>
        </div>
    );
};

export default StatsCard;
