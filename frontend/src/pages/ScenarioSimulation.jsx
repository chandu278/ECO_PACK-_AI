import React, { useMemo, useState } from 'react'
import { Grid, Save } from 'lucide-react'
import toast from 'react-hot-toast'
import { api } from '../services/api'

export default function ScenarioSimulationPage() {
  const [scenarios] = useState([
    {
      id: 1,
      name: 'Cost Reduction',
      params: {
        constraints: { max_cost_per_unit: 0.8, min_recyclability_pct: 70 },
        objectives: {
          cost_efficiency: 0.4,
          co2_impact: 0.2,
          durability: 0.2,
          recyclability: 0.1,
          supplier_reliability: 0.05,
          logistics_efficiency: 0.03,
          regulatory_compliance: 0.02,
        },
      },
    },
    {
      id: 2,
      name: 'Carbon Neutral',
      params: {
        constraints: { max_co2_impact: 0.35, min_recyclability_pct: 85 },
        objectives: {
          cost_efficiency: 0.15,
          co2_impact: 0.4,
          durability: 0.15,
          recyclability: 0.2,
          supplier_reliability: 0.05,
          logistics_efficiency: 0.03,
          regulatory_compliance: 0.02,
        },
      },
    },
    {
      id: 3,
      name: 'Supplier Diversification',
      params: {
        constraints: { min_supplier_availability: 60, max_lead_time_days: 14 },
        objectives: {
          cost_efficiency: 0.2,
          co2_impact: 0.2,
          durability: 0.2,
          recyclability: 0.15,
          supplier_reliability: 0.2,
          logistics_efficiency: 0.03,
          regulatory_compliance: 0.02,
        },
      },
    },
  ])

  const [selectedScenario, setSelectedScenario] = useState(0)
  const [isRunning, setIsRunning] = useState(false)
  const [scenarioResults, setScenarioResults] = useState([])

  const latestOptimization = useMemo(() => {
    try {
      return JSON.parse(localStorage.getItem('latest_optimization_result') || '{}')
    } catch {
      return {}
    }
  }, [])

  const productId = latestOptimization?.product?.productId || latestOptimization?.product?.id
  const baseRecommendations = latestOptimization?.recommendationsResponse?.recommendations || []
  const baselineTopScore = baseRecommendations?.[0]?.eco_score || 0

  const runScenarios = async () => {
    if (!productId) {
      toast.error('Run an optimization first to create scenario simulations')
      return
    }

    setIsRunning(true)
    try {
      await api.inputProduct({
        product_id: productId,
        category: latestOptimization?.product?.category || 'general',
        weight: Number(latestOptimization?.product?.weight || 1),
        strength: 70,
        biodegradability: 70,
        recyclability: 70,
      })

      const logistics_context = {
        shipping_distance_km: Number(latestOptimization?.product?.shippingDistance || 500),
        transport_mode: 'ground',
        handling_risk: latestOptimization?.product?.fragility === 'high' ? 80 : latestOptimization?.product?.fragility === 'low' ? 30 : 60,
        climate_exposure: latestOptimization?.product?.temperatureSensitive ? 70 : 40,
      }

      const results = await Promise.all(
        scenarios.map(async (scenario) => {
          const response = await api.getMaterialRecommendations(productId, {
            constraints: scenario.params.constraints,
            objectives: scenario.params.objectives,
            logistics_context,
          })

          const top = response?.recommendations?.[0]
          const topScore = top?.eco_score || 0

          return {
            id: scenario.id,
            name: scenario.name,
            topMaterial: top?.material || 'N/A',
            topScore,
            confidence: top?.confidence || 0,
            recommendationCount: response?.recommendations?.length || 0,
            feasibleCount: response?.decision_context?.feasible_count || 0,
            scoreDeltaPct: baselineTopScore > 0 ? ((topScore - baselineTopScore) / baselineTopScore) * 100 : 0,
          }
        })
      )

      setScenarioResults(results)
      toast.success('Scenario simulation completed')
    } catch (error) {
      console.error(error)
      const message = error?.response?.data?.error || error?.message || 'Failed to run scenarios'
      toast.error(message)
    } finally {
      setIsRunning(false)
    }
  }

  const selectedResult = scenarioResults.find((s) => s.id === scenarios[selectedScenario].id)

  return (
    <div className="p-8">
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-2">
          <Grid className="w-6 h-6 text-green-600" />
          <h1 className="text-3xl font-bold text-gray-900">Scenario Analysis</h1>
        </div>
        <p className="text-gray-600">Simulate different business strategies and their impact</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Scenarios List */}
        <div className="lg:col-span-1">
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h2 className="font-bold text-gray-900 mb-4">Saved Scenarios</h2>
            <div className="space-y-3">
              {scenarios.map((scenario, idx) => (
                <button
                  key={scenario.id}
                  onClick={() => setSelectedScenario(idx)}
                  className={`w-full p-3 rounded-lg border-2 transition-all text-left ${
                    selectedScenario === idx
                      ? 'border-green-500 bg-green-50'
                      : 'border-gray-200 bg-white hover:border-green-300'
                  }`}
                >
                  <p className="font-medium text-gray-900">{scenario.name}</p>
                  <p className="text-xs text-gray-500 mt-1">
                    {scenario.params.constraints.max_cost_per_unit ? `Cost cap ${scenario.params.constraints.max_cost_per_unit}` : ''}
                    {scenario.params.constraints.max_co2_impact ? ` CO₂ cap ${scenario.params.constraints.max_co2_impact}` : ''}
                    {scenario.params.constraints.min_supplier_availability ? ` Supplier>${scenario.params.constraints.min_supplier_availability}%` : ''}
                  </p>
                </button>
              ))}
            </div>
            <button
              onClick={runScenarios}
              disabled={isRunning}
              className="w-full mt-4 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50"
            >
              {isRunning ? 'Running Scenarios...' : 'Run Scenario Simulation'}
            </button>
          </div>
        </div>

        {/* Scenario Details */}
        <div className="lg:col-span-2">
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h2 className="font-bold text-gray-900 mb-4">{scenarios[selectedScenario].name}</h2>

            <div className="space-y-6">
              <div>
                <h3 className="font-medium text-gray-900 mb-3">Parameters</h3>
                <div className="space-y-3">
                  <div>
                    <label className="block text-sm text-gray-600 mb-1">Cost Target</label>
                    <div className="flex items-center gap-2">
                      <input type="range" min="0.5" max="1.5" step="0.1" defaultValue="1" className="flex-1" />
                      <span className="text-sm font-bold text-gray-900">Scenario profile</span>
                    </div>
                  </div>
                  <div>
                    <label className="block text-sm text-gray-600 mb-1">Sustainability Target</label>
                    <div className="flex items-center gap-2">
                      <input type="range" min="0.5" max="2" step="0.1" defaultValue="1" className="flex-1" />
                      <span className="text-sm font-bold text-gray-900">Policy-driven</span>
                    </div>
                  </div>
                </div>
              </div>

              <div>
                <h3 className="font-medium text-gray-900 mb-3">Projected Impact</h3>
                <div className="grid grid-cols-2 gap-4">
                  <div className="p-3 bg-blue-50 rounded-lg border border-blue-200">
                    <p className="text-xs text-gray-600">Top Recommendation</p>
                    <p className="text-lg font-bold text-blue-700 capitalize">{selectedResult?.topMaterial || 'Run simulation'}</p>
                  </div>
                  <div className="p-3 bg-green-50 rounded-lg border border-green-200">
                    <p className="text-xs text-gray-600">Score Change vs Baseline</p>
                    <p className="text-lg font-bold text-green-700">{selectedResult ? `${selectedResult.scoreDeltaPct.toFixed(1)}%` : '—'}</p>
                  </div>
                </div>
                <div className="grid grid-cols-2 gap-4 mt-3">
                  <div className="p-3 bg-purple-50 rounded-lg border border-purple-200">
                    <p className="text-xs text-gray-600">Confidence</p>
                    <p className="text-lg font-bold text-purple-700">{selectedResult ? `${Math.round(selectedResult.confidence * 100)}%` : '—'}</p>
                  </div>
                  <div className="p-3 bg-amber-50 rounded-lg border border-amber-200">
                    <p className="text-xs text-gray-600">Feasible Materials</p>
                    <p className="text-lg font-bold text-amber-700">{selectedResult?.feasibleCount ?? '—'}</p>
                  </div>
                </div>
              </div>

              <div className="flex gap-3 pt-4 border-t border-gray-200">
                <button className="flex-1 bg-green-600 text-white font-medium py-2 rounded-lg hover:bg-green-700 flex items-center justify-center gap-2">
                  <Save className="w-4 h-4" />
                  Save Changes
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
