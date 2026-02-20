import React from 'react'
import { Leaf } from 'lucide-react'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'

export default function SustainabilityReportPage() {
  const reportData = [
    { month: 'Jan', co2: 5200, waste: 1200, cost: 4500 },
    { month: 'Feb', co2: 4900, waste: 1100, cost: 4300 },
    { month: 'Mar', co2: 4600, waste: 1000, cost: 4100 },
    { month: 'Apr', co2: 4300, waste: 950, cost: 3900 },
    { month: 'May', co2: 4000, waste: 850, cost: 3700 },
    { month: 'Jun', co2: 3700, waste: 750, cost: 3500 },
  ]

  return (
    <div className="p-8">
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-2">
          <Leaf className="w-6 h-6 text-green-600" />
          <h1 className="text-3xl font-bold text-gray-900">Sustainability Report</h1>
        </div>
        <p className="text-gray-600">Q2 2024 Environmental Impact Analysis</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <p className="text-gray-600 text-sm">Total CO₂ Reduction</p>
          <p className="text-3xl font-bold text-green-600 mt-2">24.8 tons</p>
          <p className="text-xs text-gray-500 mt-2">vs Q1 baseline</p>
        </div>
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <p className="text-gray-600 text-sm">Waste Avoided</p>
          <p className="text-3xl font-bold text-blue-600 mt-2">5.2 tons</p>
          <p className="text-xs text-gray-500 mt-2">Total recycled material</p>
        </div>
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <p className="text-gray-600 text-sm">Forest Equivalent</p>
          <p className="text-3xl font-bold text-emerald-600 mt-2">1,200</p>
          <p className="text-xs text-gray-500 mt-2">Trees saved</p>
        </div>
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <p className="text-gray-600 text-sm">Certifications</p>
          <p className="text-3xl font-bold text-purple-600 mt-2">12</p>
          <p className="text-xs text-gray-500 mt-2">Active suppliers</p>
        </div>
      </div>

      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 mb-8">
        <h2 className="text-lg font-bold text-gray-900 mb-4">Sustainability Trends</h2>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={reportData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
            <XAxis dataKey="month" />
            <YAxis yAxisId="left" />
            <YAxis yAxisId="right" orientation="right" />
            <Tooltip />
            <Legend />
            <Line yAxisId="left" type="monotone" dataKey="co2" stroke="#ef4444" name="CO₂ (kg)" strokeWidth={2} />
            <Line yAxisId="left" type="monotone" dataKey="waste" stroke="#10b981" name="Waste (kg)" strokeWidth={2} />
            <Line yAxisId="right" type="monotone" dataKey="cost" stroke="#3b82f6" name="Cost ($)" strokeWidth={2} />
          </LineChart>
        </ResponsiveContainer>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h3 className="font-bold text-gray-900 mb-4">Top Materials by Impact</h3>
          <div className="space-y-3">
            {[
              { name: 'Recycled Cardboard', reduction: 45, color: 'bg-green-500' },
              { name: 'Bioplastic Padding', reduction: 32, color: 'bg-blue-500' },
              { name: 'Kraft Cardboard', reduction: 18, color: 'bg-yellow-500' },
            ].map(item => (
              <div key={item.name}>
                <div className="flex justify-between mb-1">
                  <p className="text-sm font-medium text-gray-700">{item.name}</p>
                  <p className="text-sm font-bold text-gray-900">{item.reduction}%</p>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div className={`${item.color} h-2 rounded-full`} style={{width: `${item.reduction}%`}} />
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h3 className="font-bold text-gray-900 mb-4">Recommendations Implemented</h3>
          <div className="space-y-4">
            <div className="flex items-start gap-3">
              <div className="w-8 h-8 rounded-full bg-green-100 flex items-center justify-center flex-shrink-0 mt-0.5">
                <span className="text-green-700 font-bold">✓</span>
              </div>
              <div>
                <p className="font-medium text-gray-900">Switch to 100% recycled packaging</p>
                <p className="text-xs text-gray-500 mt-1">+2.5% cost savings, -8% CO₂</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <div className="w-8 h-8 rounded-full bg-green-100 flex items-center justify-center flex-shrink-0 mt-0.5">
                <span className="text-green-700 font-bold">✓</span>
              </div>
              <div>
                <p className="font-medium text-gray-900">Supplier consolidation</p>
                <p className="text-xs text-gray-500 mt-1">Reduced lead times by 40%</p>
              </div>
            </div>
            <div className="flex items-start gap-3">
              <div className="w-8 h-8 rounded-full bg-blue-100 flex items-center justify-center flex-shrink-0 mt-0.5">
                <span className="text-blue-700 font-bold">→</span>
              </div>
              <div>
                <p className="font-medium text-gray-900">Pilot program: Mushroom foam</p>
                <p className="text-xs text-gray-500 mt-1">Evaluating for Q3 rollout</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
