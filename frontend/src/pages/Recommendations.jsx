import React, { useMemo, useState } from 'react'
import { TrendingUp, Check, AlertCircle, Info } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'

export default function RecommendationsPage() {
  const [selectedRecommendation, setSelectedRecommendation] = useState(0)

  const storedResult = useMemo(() => {
    try {
      return JSON.parse(localStorage.getItem('latest_optimization_result') || '{}')
    } catch {
      return {}
    }
  }, [])

  const recommendations = storedResult?.recommendationsResponse?.recommendations || []

  if (!recommendations.length) {
    return (
      <div className="p-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Recommendations</h1>
        <p className="text-gray-600">No optimization result found. Run an optimization first.</p>
      </div>
    )
  }

  const top3 = recommendations.slice(0, 3)
  const metricLookup = {
    cost: 'cost_efficiency',
    carbon: 'co2_impact',
    durability: 'durability',
    recyclability: 'recyclability',
    supplier: 'supplier_reliability',
  }

  const comparisonData = Object.entries(metricLookup).map(([label, key]) => ({
    metric: label.charAt(0).toUpperCase() + label.slice(1),
    rec1: top3[0]?.explanation?.objective_breakdown?.[key] || 0,
    rec2: top3[1]?.explanation?.objective_breakdown?.[key] || 0,
    rec3: top3[2]?.explanation?.objective_breakdown?.[key] || 0,
  }))

  const selected = recommendations[selectedRecommendation]

  return (
    <div className="p-8">
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-2">
          <TrendingUp className="w-6 h-6 text-green-600" />
          <h1 className="text-3xl font-bold text-gray-900">Recommendations</h1>
        </div>
        <p className="text-gray-600">Multi-objective optimization results for your product</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
        <div className="lg:col-span-1 space-y-3">
          {recommendations.map((rec, idx) => (
            <button
              key={rec.material.id}
              onClick={() => setSelectedRecommendation(idx)}
              className={`w-full p-4 rounded-lg border-2 transition-all text-left ${
                selectedRecommendation === idx
                  ? 'border-green-500 bg-green-50'
                  : 'border-gray-200 bg-white hover:border-green-300'
              }`}
            >
              <div className="flex items-start justify-between mb-2">
                <span
                  className={`w-7 h-7 rounded-full flex items-center justify-center text-white text-xs font-bold ${
                    rec.rank === 1 ? 'bg-green-600' : rec.rank === 2 ? 'bg-cyan-600' : 'bg-amber-600'
                  }`}
                >
                  {rec.rank}
                </span>
                <span className="text-lg font-bold text-gray-900">{Math.round(rec.eco_score)}</span>
              </div>
              <h3 className="font-semibold text-gray-900 text-sm mb-1 capitalize">{rec.material}</h3>
              <p className="text-xs text-gray-600">Material ID: {rec.material_id}</p>
              <div className="mt-3 bg-gray-200 rounded-full h-2">
                <div
                  className="bg-green-500 h-2 rounded-full"
                  style={{ width: `${Math.max(0, Math.min(100, rec.eco_score))}%` }}
                />
              </div>
            </button>
          ))}
        </div>

        <div className="lg:col-span-3 space-y-6">
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <div className="flex items-start justify-between mb-4">
              <div>
                <h2 className="text-2xl font-bold text-gray-900 capitalize">{selected.material}</h2>
                <p className="text-gray-600">{selected.material_id}</p>
              </div>
              <div className="text-right">
                <p className="text-xs text-gray-500">Overall Score</p>
                <p className="text-3xl font-bold text-green-600">{Math.round(selected.eco_score)}/100</p>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
              <div className="p-4 bg-green-50 border border-green-200 rounded-lg">
                <div className="flex items-center gap-2 mb-1">
                  <Check className="w-4 h-4 text-green-600" />
                  <p className="text-sm text-gray-700">Confidence</p>
                </div>
                <p className="text-2xl font-bold text-green-700">{Math.round((selected.confidence || 0) * 100)}%</p>
              </div>
              <div className="p-4 bg-blue-50 border border-blue-200 rounded-lg">
                <div className="flex items-center gap-2 mb-1">
                  <TrendingUp className="w-4 h-4 text-blue-600" />
                  <p className="text-sm text-gray-700">Vs Baseline</p>
                </div>
                <p className="text-2xl font-bold text-blue-700">Top Ranked</p>
              </div>
            </div>

            <div className="p-4 bg-sky-50 border border-sky-200 rounded-lg mb-6">
              <div className="flex items-start gap-2">
                <Info className="w-4 h-4 text-sky-700 mt-0.5" />
                <p className="text-sm text-sky-900">{selected.explanation?.tradeoff_summary || 'No explanation available.'}</p>
              </div>
            </div>

            <h3 className="font-bold text-gray-900 mb-3">Score Breakdown</h3>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-3 mb-6">
              {[
                ['Cost', selected.explanation?.objective_breakdown?.cost_efficiency || 0],
                ['Carbon', selected.explanation?.objective_breakdown?.co2_impact || 0],
                ['Durability', selected.explanation?.objective_breakdown?.durability || 0],
                ['Recyclability', selected.explanation?.objective_breakdown?.recyclability || 0],
                ['Supplier', selected.explanation?.objective_breakdown?.supplier_reliability || 0],
                ['Compliance', selected.explanation?.objective_breakdown?.regulatory_compliance || 0],
              ].map(([name, score]) => (
                <div key={name} className="p-3 border border-gray-200 rounded-lg">
                  <p className="text-xs text-gray-600">{name}</p>
                  <p className="text-xl font-bold text-gray-900">{Math.round(score)}</p>
                </div>
              ))}
            </div>

            <h3 className="font-bold text-gray-900 mb-3">Material Specifications</h3>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
              <div>
                <p className="text-xs text-gray-600">Cost/Unit</p>
                <p className="text-lg font-bold text-gray-900">${selected.cost_per_unit}</p>
              </div>
              <div>
                <p className="text-xs text-gray-600">Carbon/Unit</p>
                <p className="text-lg font-bold text-gray-900">{selected.co2_impact} kg</p>
              </div>
              <div>
                <p className="text-xs text-gray-600">Recyclability</p>
                <p className="text-lg font-bold text-gray-900">{selected.recyclability}%</p>
              </div>
              <div>
                <p className="text-xs text-gray-600">Cost Efficiency</p>
                <p className="text-lg font-bold text-gray-900">{selected.cost_efficiency}</p>
              </div>
              <div>
                <p className="text-xs text-gray-600">Strength</p>
                <p className="text-lg font-bold text-gray-900">{selected.strength}</p>
              </div>
              <div>
                <p className="text-xs text-gray-600">Suitability</p>
                <p className="text-lg font-bold text-gray-900">{Math.round((selected.suitability || 0) * 100)}%</p>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h3 className="font-bold text-gray-900 mb-4">Comparison with Alternatives</h3>
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={comparisonData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
                <XAxis dataKey="metric" stroke="#6b7280" />
                <YAxis stroke="#6b7280" />
                <Tooltip />
                <Legend />
                <Bar dataKey="rec1" fill="#10b981" name={(top3[0]?.material || 'Top 1').substring(0, 20)} />
                <Bar dataKey="rec2" fill="#06b6d4" name={(top3[1]?.material || 'Top 2').substring(0, 20)} />
                <Bar dataKey="rec3" fill="#f59e0b" name={(top3[2]?.material || 'Top 3').substring(0, 20)} />
              </BarChart>
            </ResponsiveContainer>
          </div>

          <div className="flex gap-4">
            <button className="flex-1 bg-green-600 text-white font-medium py-3 rounded-lg hover:bg-green-700 transition-colors flex items-center justify-center gap-2">
              <Check className="w-5 h-5" />
              Accept Recommendation
            </button>
            <button className="flex-1 border border-gray-300 text-gray-700 font-medium py-3 rounded-lg hover:bg-gray-50 transition-colors flex items-center justify-center gap-2">
              <AlertCircle className="w-5 h-5" />
              Request Samples
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
