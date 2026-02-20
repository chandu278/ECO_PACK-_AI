import React, { useState } from 'react'
import { Zap } from 'lucide-react'
import toast from 'react-hot-toast'
import { useNavigate } from 'react-router-dom'
import { api } from '../services/api'

export default function OptimizationPage() {
  const navigate = useNavigate()
  const [product, setProduct] = useState({
    id: '',
    name: '',
    category: 'electronics',
    weight: '',
    fragility: 'medium',
    shippingDistance: '',
    temperatureSensitive: false,
  })

  const [constraints, setConstraints] = useState({
    maxCost: '',
    minRecyclability: '',
    minStrength: '',
    requiredRegion: 'GLOBAL',
    requiredCertifications: [],
  })

  const [objectives, setObjectives] = useState({
    costWeight: 0.25,
    carbonWeight: 0.25,
    durabilityWeight: 0.20,
    recyclabilityWeight: 0.20,
    supplierWeight: 0.05,
    complianceWeight: 0.05,
  })

  const [isOptimizing, setIsOptimizing] = useState(false)

  const fragilityToIndex = (fragility) => {
    if (fragility === 'high') return 85
    if (fragility === 'low') return 30
    return 60
  }

  const handleProductChange = (e) => {
    const { name, value, type, checked } = e.target
    setProduct(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }))
  }

  const handleConstraintChange = (e) => {
    const { name, value, type, checked } = e.target
    setConstraints(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : (isNaN(value) ? value : parseFloat(value))
    }))
  }

  const handleOptimize = async (e) => {
    e.preventDefault()
    setIsOptimizing(true)

    try {
      const productId = product.id?.trim() || `PROD-${Date.now()}`

      const inputPayload = {
        product_id: productId,
        category: product.category,
        weight: Number(product.weight || 0),
        strength: Number(constraints.minStrength || 70),
        biodegradability: Number(constraints.minRecyclability || 75),
        recyclability: Number(constraints.minRecyclability || 75),
        fragility_index: fragilityToIndex(product.fragility),
        temperature_sensitivity: product.temperatureSensitive ? 80 : 30,
        moisture_sensitivity: 50,
        required_protection_level: fragilityToIndex(product.fragility),
      }

      await api.inputProduct(inputPayload)

      const recommendationPayload = {
        constraints: {
          max_cost_per_unit: constraints.maxCost || undefined,
          min_recyclability_pct: constraints.minRecyclability || undefined,
          min_strength: constraints.minStrength || undefined,
          required_region: constraints.requiredRegion === 'GLOBAL' ? 'global' : constraints.requiredRegion,
          required_certifications: constraints.requiredCertifications || [],
        },
        objectives: {
          cost_efficiency: objectives.costWeight,
          co2_impact: objectives.carbonWeight,
          durability: objectives.durabilityWeight,
          recyclability: objectives.recyclabilityWeight,
          supplier_reliability: objectives.supplierWeight,
          logistics_efficiency: 0.03,
          regulatory_compliance: objectives.complianceWeight,
        },
        logistics_context: {
          shipping_distance_km: Number(product.shippingDistance || 500),
          transport_mode: 'ground',
          handling_risk: fragilityToIndex(product.fragility),
          climate_exposure: product.temperatureSensitive ? 70 : 40,
        },
      }

      const recommendationResponse = await api.getMaterialRecommendations(productId, recommendationPayload)

      localStorage.setItem('latest_optimization_result', JSON.stringify({
        product: { ...product, productId },
        recommendationsResponse: recommendationResponse,
      }))

      toast.success('Optimization completed!')
      navigate('/recommendations')
    } catch (error) {
      console.error(error)
      const message = error?.response?.data?.message || error?.response?.data?.error || error?.message || 'Optimization failed'
      toast.error(message)
    } finally {
      setIsOptimizing(false)
    }
  }

  return (
    <div className="p-8">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-2">
          <Zap className="w-6 h-6 text-green-600" />
          <h1 className="text-3xl font-bold text-gray-900">Optimize Packaging</h1>
        </div>
        <p className="text-gray-600">Define your product requirements and optimization goals</p>
      </div>

      <form onSubmit={handleOptimize} className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Product Specification */}
        <div className="lg:col-span-1 bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h2 className="text-lg font-bold text-gray-900 mb-4">Product Details</h2>
          
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Product Name *</label>
              <input
                type="text"
                name="name"
                value={product.name}
                onChange={handleProductChange}
                placeholder="e.g., Premium Speaker"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:border-green-500 focus:ring-1 focus:ring-green-500"
                required
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Category</label>
              <select
                name="category"
                value={product.category}
                onChange={handleProductChange}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:border-green-500 focus:ring-1 focus:ring-green-500"
              >
                <option>electronics</option>
                <option>fragile</option>
                <option>food</option>
                <option>textiles</option>
                <option>other</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Weight (kg)</label>
              <input
                type="number"
                name="weight"
                value={product.weight}
                onChange={handleProductChange}
                placeholder="2.5"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:border-green-500 focus:ring-1 focus:ring-green-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Fragility Level</label>
              <select
                name="fragility"
                value={product.fragility}
                onChange={handleProductChange}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:border-green-500 focus:ring-1 focus:ring-green-500"
              >
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Shipping Distance (km)</label>
              <input
                type="number"
                name="shippingDistance"
                value={product.shippingDistance}
                onChange={handleProductChange}
                placeholder="5000"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:border-green-500 focus:ring-1 focus:ring-green-500"
              />
            </div>

            <label className="flex items-center gap-2">
              <input
                type="checkbox"
                name="temperatureSensitive"
                checked={product.temperatureSensitive}
                onChange={handleProductChange}
                className="w-4 h-4 text-green-600 rounded"
              />
              <span className="text-sm text-gray-700">Temperature Sensitive</span>
            </label>
          </div>
        </div>

        {/* Business Constraints */}
        <div className="lg:col-span-1 bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h2 className="text-lg font-bold text-gray-900 mb-4">Business Constraints</h2>
          
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Max Cost/Unit ($)</label>
              <input
                type="number"
                name="maxCost"
                value={constraints.maxCost}
                onChange={handleConstraintChange}
                placeholder="5.00"
                step="0.01"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:border-green-500 focus:ring-1 focus:ring-green-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Min Recyclability (%)</label>
              <input
                type="number"
                name="minRecyclability"
                value={constraints.minRecyclability}
                onChange={handleConstraintChange}
                min="0"
                max="100"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:border-green-500 focus:ring-1 focus:ring-green-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Min Strength Rating</label>
              <input
                type="number"
                name="minStrength"
                value={constraints.minStrength}
                onChange={handleConstraintChange}
                min="0"
                max="100"
                placeholder="50"
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:border-green-500 focus:ring-1 focus:ring-green-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Required Region</label>
              <select
                name="requiredRegion"
                value={constraints.requiredRegion}
                onChange={handleConstraintChange}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:border-green-500 focus:ring-1 focus:ring-green-500"
              >
                <option value="GLOBAL">Global</option>
                <option value="US">US</option>
                <option value="EU">EU</option>
                <option value="CHINA">China</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">Required Certifications</label>
              <div className="space-y-2">
                {['FSC', 'PEFC', 'ISO9001', 'CRADLE2CRADLE'].map(cert => (
                  <label key={cert} className="flex items-center gap-2">
                    <input type="checkbox" className="w-4 h-4 text-green-600 rounded" />
                    <span className="text-sm text-gray-700">{cert}</span>
                  </label>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Optimization Objectives */}
        <div className="lg:col-span-1 bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h2 className="text-lg font-bold text-gray-900 mb-4">Optimization Weights</h2>
          <p className="text-xs text-gray-500 mb-4">Adjust how important each factor is</p>
          
          <div className="space-y-4">
            {[
              { key: 'costWeight', label: 'Cost Efficiency', icon: '💰' },
              { key: 'carbonWeight', label: 'Carbon Footprint', icon: '🌍' },
              { key: 'durabilityWeight', label: 'Durability', icon: '💪' },
              { key: 'recyclabilityWeight', label: 'Recyclability', icon: '♻️' },
            ].map(({ key, label, icon }) => (
              <div key={key}>
                <div className="flex items-center justify-between mb-2">
                  <label className="text-sm font-medium text-gray-700">
                    <span className="mr-2">{icon}</span>{label}
                  </label>
                  <span className="text-sm font-bold text-green-600">{(objectives[key] * 100).toFixed(0)}%</span>
                </div>
                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.05"
                  value={objectives[key]}
                  onChange={(e) => setObjectives(prev => ({ ...prev, [key]: parseFloat(e.target.value) }))}
                  className="w-full"
                />
              </div>
            ))}
          </div>

          {/* Submit Button */}
          <button
            type="submit"
            disabled={isOptimizing || !product.name}
            className="w-full mt-6 bg-gradient-to-r from-green-500 to-emerald-600 text-white font-medium py-3 rounded-lg hover:shadow-lg transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
          >
            <Zap className="w-4 h-4" />
            {isOptimizing ? 'Optimizing...' : 'Run Optimization'}
          </button>
        </div>
      </form>
    </div>
  )
}
