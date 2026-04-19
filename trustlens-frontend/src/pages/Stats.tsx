import React from 'react';
import { useQuery } from '@tanstack/react-query';
import { BarChart3, PieChart as PieChartIcon, TrendingUp, Shield } from 'lucide-react';
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { trustLensAPI } from '../services/api';

const Stats: React.FC = () => {
    const { data: statsData, isLoading } = useQuery({
        queryKey: ['stats'],
        queryFn: () => trustLensAPI.stats().then(res => res.data),
    });

    if (isLoading) {
        return (
            <div className="container mx-auto px-4 py-12">
                <div className="text-center">
                    <div className="inline-block animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-trust-blue"></div>
                    <p className="mt-4 text-gray-600">Loading statistics...</p>
                </div>
            </div>
        );
    }

    const industryData = statsData?.data_coverage?.companies_by_industry
        ? Object.entries(statsData.data_coverage.companies_by_industry).map(([name, value]) => ({ name, value }))
        : [];

    const largestBreaches = statsData?.largest_breaches || [];

    const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884D8', '#82CA9D'];

    return (
        <div className="container mx-auto px-4 py-8">
            <h1 className="text-3xl font-bold text-gray-900 mb-2">TrustLens Statistics</h1>
            <p className="text-gray-600 mb-8">Transparent data about our coverage and methodology.</p>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-12">
                {/* Database Coverage Card */}
                <div className="bg-white rounded-xl shadow-sm border p-6">
                    <h2 className="text-xl font-bold text-gray-900 mb-6 flex items-center">
                        <Shield className="mr-2" size={20} />
                        Database Coverage
                    </h2>
                    <div className="space-y-6">
                        <div className="flex items-center justify-between">
                            <div className="text-center">
                                <div className="text-3xl font-bold text-trust-blue">
                                    {statsData?.data_coverage?.total_companies_with_verified_data || 0}
                                </div>
                                <div className="text-gray-600">Verified Companies</div>
                            </div>
                            <div className="text-center">
                                <div className="text-3xl font-bold text-trust-blue">
                                    {statsData?.data_coverage?.total_verified_breaches || 0}
                                </div>
                                <div className="text-gray-600">Verified Breaches</div>
                            </div>
                        </div>

                        <div>
                            <h3 className="font-semibold text-gray-900 mb-4 flex items-center">
                                <PieChartIcon className="mr-2" size={16} />
                                Companies by Industry
                            </h3>
                            <ResponsiveContainer width="100%" height={300}>
                                <PieChart>
                                    <Pie
                                        data={industryData}
                                        cx="50%"
                                        cy="50%"
                                        labelLine={false}
                                        label={(entry) => `${entry.name}: ${entry.value}`}
                                        outerRadius={80}
                                        fill="#8884d8"
                                        dataKey="value"
                                    >
                                        {industryData.map((_, index) => (
                                            <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                                        ))}
                                    </Pie>
                                    <Tooltip />
                                </PieChart>
                            </ResponsiveContainer>
                        </div>
                    </div>
                </div>

                {/* Largest Breaches Card */}
                <div className="bg-white rounded-xl shadow-sm border p-6">
                    <h2 className="text-xl font-bold text-gray-900 mb-6 flex items-center">
                        <BarChart3 className="mr-2" size={20} />
                        Largest Breaches
                    </h2>
                    <ResponsiveContainer width="100%" height={400}>
                        <BarChart data={largestBreaches.slice(0, 5)}>
                            <CartesianGrid strokeDasharray="3 3" />
                            <XAxis dataKey="company" />
                            <YAxis />
                            <Tooltip formatter={(value) => [`${value} users`, 'Affected']} />
                            <Legend />
                            <Bar dataKey="users_affected" name="Users Affected" fill="#EF4444" />
                        </BarChart>
                    </ResponsiveContainer>
                </div>
            </div>

            {/* System Principles */}
            <div className="bg-white rounded-xl shadow-sm border p-6">
                <h2 className="text-xl font-bold text-gray-900 mb-6 flex items-center">
                    <TrendingUp className="mr-2" size={20} />
                    System Principles
                </h2>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                    {statsData?.system_status?.principles?.map((principle: string, index: number) => (
                        <div key={index} className="flex items-start space-x-3">
                            <div className="flex-shrink-0 w-6 h-6 rounded-full bg-trust-blue flex items-center justify-center">
                                <div className="text-white text-sm">✓</div>
                            </div>
                            <p className="text-gray-700">{principle}</p>
                        </div>
                    ))}
                </div>
            </div>
        </div>
    );
};

export default Stats;
