import React, { useState, useEffect } from 'react'
import { ArrowUpRight, TrendingDown, Package, Leaf, DollarSign, Target } from 'lucide-react'
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts'

const Dashboard = () => {
  const [metrics, setMetrics] = useState({
    totalOptimizations: 247,
    totalCostSavings: 45230,
    totalCO2Reduction: 892,
    avgCarbonPerUnit: 0.85,
    materialsUsed: 36,
    adoptionRate: 78,
  })

  const trendData = [
    { month: 'Jan', cost: 4000, co2: 2400 },
    { month: 'Feb', cost: 3800, co2: 2210 },
    { month: 'Mar', cost: 3600, co2: 2000 },
    { month: 'Apr', cost: 3400, co2: 1890 },
    { month: 'May', cost: 3200, co2: 1700 },
    { month: 'Jun', cost: 3000, co2: 1600 },
  ]

  const topMaterials = [
    { name: 'Recycled Cardboard', value: 35, fill: '#10b981' },
    { name: 'Bioplastic Padding', value: 25, fill: '#06b6d4' },
    { name: 'Kraft Box', value: 20, fill: '#f59e0b' },
    { name: 'Eco Foam', value: 15, fill: '#8b5cf6' },
    { name: 'Others', value: 5, fill: '#6b7280' },
  ]

  return (
    <div className="p-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600 mt-2">Real-time insights into your packaging optimization</p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
        {/* Total Optimizations */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600 text-sm font-medium">Total Optimizations</p>
              <p className="text-3xl font-bold text-gray-900 mt-2">{metrics.totalOptimizations}</p>
              <p className="text-green-600 text-sm mt-3 flex items-center gap-1">
                <ArrowUpRight className="w-4 h-4" />
                +12% this month
              </p>
            </div>
            <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center">
              <Target className="w-6 h-6 text-blue-600" />
            </div>
          </div>
        </div>

        {/* Cost Savings */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600 text-sm font-medium">Total Cost Savings</p>
              <p className="text-3xl font-bold text-gray-900 mt-2">${metrics.totalCostSavings.toLocaleString()}</p>
              <p className="text-red-600 text-sm mt-3 flex items-center gap-1">
                <TrendingDown className="w-4 h-4" />
                -8% from baseline
              </p>
            </div>
            <div className="w-12 h-12 bg-green-100 rounded-lg flex items-center justify-center">
              <DollarSign className="w-6 h-6 text-green-600" />
            </div>
          </div>
        </div>

        {/* CO2 Reduction */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600 text-sm font-medium">Total CO₂ Reduction</p>
              <p className="text-3xl font-bold text-gray-900 mt-2">{metrics.totalCO2Reduction} kg</p>
              <p className="text-green-600 text-sm mt-3 flex items-center gap-1">
                <ArrowUpRight className="w-4 h-4" />
                +15% vs last quarter
              </p>
            </div>
            <div className="w-12 h-12 bg-emerald-100 rounded-lg flex items-center justify-center">
              <Leaf className="w-6 h-6 text-emerald-600" />
            </div>
          </div>
        </div>

        {/* Adoption Rate */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600 text-sm font-medium">Adoption Rate</p>
              <p className="text-3xl font-bold text-gray-900 mt-2">{metrics.adoptionRate}%</p>
              <p className="text-orange-600 text-sm mt-3">Recommendations implemented</p>
            </div>
            <div className="w-12 h-12 bg-orange-100 rounded-lg flex items-center justify-center">
              <ArrowUpRight className="w-6 h-6 text-orange-600" />
            </div>
          </div>
        </div>

        {/* Materials Used */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600 text-sm font-medium">Materials Used</p>
              <p className="text-3xl font-bold text-gray-900 mt-2">{metrics.materialsUsed}</p>
              <p className="text-blue-600 text-sm mt-3 flex items-center gap-1">
                <Package className="w-4 h-4" />
                In active use
              </p>
            </div>
            <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center">
              <Package className="w-6 h-6 text-blue-600" />
            </div>
          </div>
        </div>

        {/* Avg Carbon Per Unit */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600 text-sm font-medium">Avg Carbon/Unit</p>
              <p className="text-3xl font-bold text-gray-900 mt-2">{metrics.avgCarbonPerUnit} kg</p>
              <p className="text-green-600 text-sm mt-3">-12% month over month</p>
            </div>
            <div className="w-12 h-12 bg-purple-100 rounded-lg flex items-center justify-center">
              <Leaf className="w-6 h-6 text-purple-600" />
            </div>
          </div>
        </div>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Trend Chart */}
        <div className="lg:col-span-2 bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h2 className="text-lg font-bold text-gray-900 mb-4">Cost & Carbon Trends</h2>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={trendData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
              <XAxis dataKey="month" stroke="#6b7280" />
              <YAxis stroke="#6b7280" />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="cost" stroke="#10b981" strokeWidth={2} name="Cost ($)" />
              <Line type="monotone" dataKey="co2" stroke="#f59e0b" strokeWidth={2} name="CO₂ (kg)" />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* Material Distribution */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h2 className="text-lg font-bold text-gray-900 mb-4">Material Distribution</h2>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie data={topMaterials} cx="50%" cy="50%" labelLine={false} outerRadius={80} fill="#8884d8" dataKey="value">
                {topMaterials.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.fill} />
                ))}
              </Pie>
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Recent Optimizations */}
      <div className="mt-8 bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h2 className="text-lg font-bold text-gray-900 mb-4">Recent Optimizations</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="border-b border-gray-200">
              <tr>
                <th className="px-6 py-3 text-left text-gray-600 font-medium">Product</th>
                <th className="px-6 py-3 text-left text-gray-600 font-medium">Recommended Material</th>
                <th className="px-6 py-3 text-left text-gray-600 font-medium">Score</th>
                <th className="px-6 py-3 text-left text-gray-600 font-medium">Savings</th>
                <th className="px-6 py-3 text-left text-gray-600 font-medium">Date</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {[1, 2, 3, 4, 5].map((i) => (
                <tr key={i} className="hover:bg-gray-50">
                  <td className="px-6 py-4 text-gray-900 font-medium">Product #{i}</td>
                  <td className="px-6 py-4 text-gray-700">Recycled Cardboard</td>
                  <td className="px-6 py-4"><span className="px-2 py-1 bg-green-100 text-green-800 rounded text-xs font-medium">94/100</span></td>
                  <td className="px-6 py-4 text-green-600 font-medium">-$2.50</td>
                  <td className="px-6 py-4 text-gray-500">2 hours ago</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

export default Dashboard
