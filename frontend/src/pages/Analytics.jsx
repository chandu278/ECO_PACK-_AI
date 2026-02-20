import React from 'react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'

export default function AnalyticsPage() {
  const data = [
    { period: 'Week 1', optimizations: 15, adoption: 12, savings: 450 },
    { period: 'Week 2', optimizations: 18, adoption: 15, savings: 520 },
    { period: 'Week 3', optimizations: 22, adoption: 19, savings: 620 },
    { period: 'Week 4', optimizations: 28, adoption: 24, savings: 780 },
  ]

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Analytics</h1>
        <p className="text-gray-600 mt-2">Performance metrics and insights</p>
      </div>

      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 mb-8">
        <h2 className="text-lg font-bold text-gray-900 mb-4">Weekly Performance</h2>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={data}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
            <XAxis dataKey="period" stroke="#6b7280" />
            <YAxis stroke="#6b7280" />
            <Tooltip />
            <Legend />
            <Bar dataKey="optimizations" fill="#10b981" name="Optimizations" />
            <Bar dataKey="adoption" fill="#06b6d4" name="Adopted" />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <p className="text-gray-600 text-sm">Avg Recommendation Score</p>
          <p className="text-3xl font-bold text-blue-600 mt-2">87.2</p>
          <p className="text-xs text-gray-500 mt-2">/100</p>
        </div>
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <p className="text-gray-600 text-sm">Model Accuracy</p>
          <p className="text-3xl font-bold text-green-600 mt-2">92.1%</p>
          <p className="text-xs text-gray-500 mt-2">Validation set</p>
        </div>
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <p className="text-gray-600 text-sm">Avg Response Time</p>
          <p className="text-3xl font-bold text-orange-600 mt-2">1.23s</p>
          <p className="text-xs text-gray-500 mt-2">Optimization</p>
        </div>
      </div>
    </div>
  )
}
