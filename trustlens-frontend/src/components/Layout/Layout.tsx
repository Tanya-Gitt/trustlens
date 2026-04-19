import React from 'react';
import Header from './Header';
import { Footer } from './Footer';

interface LayoutProps {
    children: React.ReactNode;
}

export const Layout: React.FC<LayoutProps> = ({ children }) => {
    return (
        <div className="min-h-screen bg-slate-950 text-white flex flex-col font-sans selection:bg-trust-blue/30">
            <Header />
            <main className="flex-1 pt-24 px-4 pb-12 w-full max-w-7xl mx-auto">
                {children}
            </main>
            <Footer />
        </div>
    );
};
