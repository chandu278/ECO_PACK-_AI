import React, { useState } from 'react'
import { Settings, Save, Key } from 'lucide-react'

export default function SettingsPage() {
  const [activeTab, setActiveTab] = useState('organization')
  const [settings, setSettings] = useState({
    organizationName: 'TechShip Logistics',
    industry: 'E-commerce & Logistics',
    country: 'United States',
    maxCostPerUnit: 2.5,
    minRecyclability: 75,
    requiredCertifications: ['FSC', 'ISO9001'],
  })

  const handleChange = (field, value) => {
    setSettings(prev => ({ ...prev, [field]: value }))
  }

  return (
    <div className="p-8">
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-2">
          <Settings className="w-6 h-6 text-green-600" />
          <h1 className="text-3xl font-bold text-gray-900">Settings</h1>
        </div>
        <p className="text-gray-600">Manage organization and optimization preferences</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Sidebar Navigation */}
        <div className="lg:col-span-1">
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4 space-y-2">
            {['organization', 'constraints', 'objectives', 'api'].map(tab => (
              <button
                key={tab}
                onClick={() => setActiveTab(tab)}
                className={`w-full px-4 py-2 rounded-lg text-left transition-colors ${
                  activeTab === tab
                    ? 'bg-green-50 text-green-700 font-medium border-l-2 border-green-600'
                    : 'text-gray-700 hover:bg-gray-50'
                }`}
              >
                {tab.charAt(0).toUpperCase() + tab.slice(1)}
              </button>
            ))}
          </div>
        </div>

        {/* Settings Content */}
        <div className="lg:col-span-3">
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            {activeTab === 'organization' && (
              <div className="space-y-6">
                <h2 className="text-xl font-bold text-gray-900">Organization</h2>
                
                <div>
                  <label className="block text-sm font-medium text-gray-900 mb-2">Organization Name</label>
                  <input
                    type="text"
                    value={settings.organizationName}
                    onChange={(e) => handleChange('organizationName', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg text-gray-900 focus:ring-2 focus:ring-green-500 focus:border-transparent"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-900 mb-2">Industry</label>
                  <select
                    value={settings.industry}
                    onChange={(e) => handleChange('industry', e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg text-gray-900 focus:ring-2 focus:ring-green-500"
                  >
                    <option>E-commerce & Logistics</option>
                    <option>Manufacturing</option>
                    <option>Retail</option>
                    <option>Food & Beverage</option>
                  </select>
                </div>

                <div className="flex gap-3 pt-4 border-t border-gray-200">
                  <button className="flex-1 bg-green-600 text-white font-medium py-2 rounded-lg hover:bg-green-700 flex items-center justify-center gap-2">
                    <Save className="w-4 h-4" />
                    Save Changes
                  </button>
                </div>
              </div>
            )}

            {activeTab === 'constraints' && (
              <div className="space-y-6">
                <h2 className="text-xl font-bold text-gray-900">Business Constraints</h2>
                
                <div>
                  <label className="block text-sm font-medium text-gray-900 mb-2">Max Cost per Unit ($)</label>
                  <input
                    type="number"
                    value={settings.maxCostPerUnit}
                    onChange={(e) => handleChange('maxCostPerUnit', e.target.value)}
                    step="0.1"
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg text-gray-900 focus:ring-2 focus:ring-green-500"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-900 mb-2">Minimum Recyclability (%)</label>
                  <input
                    type="number"
                    value={settings.minRecyclability}
                    onChange={(e) => handleChange('minRecyclability', e.target.value)}
                    min="0"
                    max="100"
                    className="w-full px-3 py-2 border border-gray-300 rounded-lg text-gray-900 focus:ring-2 focus:ring-green-500"
                  />
                </div>

                <div className="flex gap-3 pt-4 border-t border-gray-200">
                  <button className="flex-1 bg-green-600 text-white font-medium py-2 rounded-lg hover:bg-green-700 flex items-center justify-center gap-2">
                    <Save className="w-4 h-4" />
                    Save Constraints
                  </button>
                </div>
              </div>
            )}

            {activeTab === 'objectives' && (
              <div className="space-y-6">
                <h2 className="text-xl font-bold text-gray-900">Optimization Objectives</h2>
                
                <div className="space-y-4">
                  {[
                    { name: 'Cost Efficiency', weight: 25 },
                    { name: 'Carbon Footprint', weight: 25 },
                    { name: 'Durability', weight: 20 },
                    { name: 'Recyclability', weight: 20 },
                  ].map(obj => (
                    <div key={obj.name}>
                      <div className="flex justify-between mb-1">
                        <label className="text-sm font-medium text-gray-900">{obj.name}</label>
                        <span className="text-sm font-bold text-gray-700">{obj.weight}%</span>
                      </div>
                      <input type="range" min="0" max="100" defaultValue={obj.weight} className="w-full" />
                    </div>
                  ))}
                </div>

                <div className="flex gap-3 pt-4 border-t border-gray-200">
                  <button className="flex-1 bg-green-600 text-white font-medium py-2 rounded-lg hover:bg-green-700 flex items-center justify-center gap-2">
                    <Save className="w-4 h-4" />
                    Save Objectives
                  </button>
                </div>
              </div>
            )}

            {activeTab === 'api' && (
              <div className="space-y-6">
                <h2 className="text-xl font-bold text-gray-900">API Keys</h2>
                
                <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
                  <p className="text-sm text-yellow-800">Keep API keys confidential. Regenerating will invalidate existing keys.</p>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-900 mb-2">Primary API Key</label>
                  <div className="flex gap-2">
                    <div className="flex-1 px-3 py-2 border border-gray-300 rounded-lg bg-gray-50 text-gray-600 font-mono text-sm flex items-center">
                      sk_live_••••••••••••••••
                    </div>
                    <button className="px-4 py-2 border border-gray-300 bg-white text-gray-700 rounded-lg hover:bg-gray-50">
                      Copy
                    </button>
                  </div>
                </div>

                <div className="flex gap-3 pt-4 border-t border-gray-200">
                  <button className="px-6 py-2 bg-red-600 text-white font-medium rounded-lg hover:bg-red-700">
                    Regenerate Key
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
