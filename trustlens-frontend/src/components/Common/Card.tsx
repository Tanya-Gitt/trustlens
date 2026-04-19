import React from 'react';

interface CardProps {
    children: React.ReactNode;
    className?: string;
    title?: string;
}

export const Card: React.FC<CardProps> = ({ children, className = '', title }) => {
    return (
        <div className={`bg-slate-900 border border-slate-800 rounded-xl p-6 shadow-lg ${className}`}>
            {title && (
                <h3 className="text-gray-400 text-sm font-medium uppercase tracking-wider mb-4 border-b border-slate-800 pb-2">
                    {title}
                </h3>
            )}
            {children}
        </div>
    );
};
