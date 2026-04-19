import React from 'react';
import { Github } from 'lucide-react';

export const Footer: React.FC = () => {
    return (
        <footer className="border-t border-white/10 bg-slate-950 mt-auto py-8">
            <div className="max-w-7xl mx-auto px-4 flex flex-col md:flex-row items-center justify-between gap-4">
                <div className="text-gray-400 text-sm">
                    © {new Date().getFullYear()} TrustLens. Verified Security Analytics.
                </div>

                <div className="flex items-center space-x-6 text-sm text-gray-500">
                    <a href="#" className="hover:text-trust-blue transition-colors">Privacy Policy</a>
                    <a href="#" className="hover:text-trust-blue transition-colors">Terms of Service</a>
                    <a href="https://github.com" target="_blank" rel="noopener noreferrer" className="hover:text-white transition-colors">
                        <Github className="w-5 h-5" />
                    </a>
                </div>
            </div>
        </footer>
    );
};
