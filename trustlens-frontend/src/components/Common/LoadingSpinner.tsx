import React from 'react';

export const LoadingSpinner: React.FC = () => {
    return (
        <div className="flex justify-center items-center py-12">
            <div className="w-8 h-8 border-4 border-trust-blue/30 border-t-trust-blue rounded-full animate-spin"></div>
        </div>
    );
};
