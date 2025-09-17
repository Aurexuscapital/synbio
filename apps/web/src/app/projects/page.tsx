'use client'

import Link from 'next/link'
import { useState, useEffect } from 'react'

export default function ProjectsPage() {
  const [goal, setGoal] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<any>(null)
  const [simulationLoading, setSimulationLoading] = useState(false)
  const [experimentLoading, setExperimentLoading] = useState(false)
  const [simulationResult, setSimulationResult] = useState<any>(null)
  const [experimentResult, setExperimentResult] = useState<any>(null)

  const handleGenerateDesign = async () => {
    if (!goal.trim()) return
    
    setLoading(true)
    try {
      const response = await fetch('http://localhost:8080/api/t2d/generate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ 
          goal,
          context: '',
          project_id: null
        }),
      })
      
      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail?.error || 'Failed to generate design')
      }
      
      const data = await response.json()
      setResult(data)
    } catch (error) {
      console.error('Error:', error)
      alert(`Failed to generate design: ${error.message}`)
    } finally {
      setLoading(false)
    }
  }

  const loadExample = () => {
    setGoal('Create a protein that produces insulin for diabetes treatment')
  }

  const clearGoal = () => {
    setGoal('')
  }

  const handleRunSimulation = async () => {
    if (!result?.design_id) return
    
    setSimulationLoading(true)
    try {
      const response = await fetch('http://localhost:8080/simulate', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          sequence: 'MKWVTFISLLFLFSSAYS', // Mock sequence
          gem: 'yeastGEM',
          conditions: { temperature: 37, ph: 7.0 }
        }),
      })
      
      if (!response.ok) {
        throw new Error('Failed to run simulation')
      }
      
      const data = await response.json()
      setSimulationResult(data)
    } catch (error) {
      console.error('Simulation error:', error)
      alert('Failed to run simulation. Please try again.')
    } finally {
      setSimulationLoading(false)
    }
  }

  const handleRunExperiment = async () => {
    if (!result?.design_id) return
    
    setExperimentLoading(true)
    try {
      const response = await fetch('http://localhost:8080/api/experiments/submit', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          design_id: result.design_id,
          experiment_type: 'protein_expression',
          specifications: result.design,
          priority: 'normal'
        }),
      })
      
      if (!response.ok) {
        throw new Error('Failed to submit experiment')
      }
      
      const data = await response.json()
      setExperimentResult(data)
    } catch (error) {
      console.error('Experiment error:', error)
      alert('Failed to submit experiment. Please try again.')
    } finally {
      setExperimentLoading(false)
    }
  }
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      {/* Header */}
      <header className="border-b bg-white/80 backdrop-blur-sm">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <div className="h-8 w-8 text-blue-600">🧬</div>
              <h1 className="text-2xl font-bold text-gray-900">SynBio Cloud</h1>
            </div>
            <nav className="flex items-center space-x-4">
              <Link href="/" className="px-4 py-2 border border-gray-300 rounded hover:bg-gray-50">
                Home
              </Link>
              <Link href="/projects" className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700">
                Projects
              </Link>
            </nav>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-4 py-12">
        <div className="max-w-4xl mx-auto">
          <h1 className="text-4xl font-bold text-gray-900 mb-8">Your Projects</h1>
          
          {/* Text-to-Design Section */}
          <div className="bg-white rounded-lg shadow-lg p-8 mb-8">
            <div className="flex items-center mb-6">
              <div className="h-12 w-12 text-blue-600 text-3xl mr-4">🧪</div>
              <div>
                <h2 className="text-2xl font-bold text-gray-900">Text-to-Design</h2>
                <p className="text-gray-600">Describe your biological goal and get AI-generated designs</p>
              </div>
            </div>
            
            <div className="space-y-4">
              <div>
                <label htmlFor="goal" className="block text-sm font-medium text-gray-700 mb-2">
                  What do you want to create?
                </label>
                <textarea
                  id="goal"
                  rows={4}
                  value={goal}
                  onChange={(e) => setGoal(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="e.g., Create a protein that produces insulin for diabetes treatment..."
                />
              </div>
              
              <div className="flex space-x-4">
                <button 
                  onClick={handleGenerateDesign}
                  disabled={loading || !goal.trim()}
                  className="px-6 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {loading ? 'Generating...' : 'Generate Design'}
                </button>
                <button 
                  onClick={loadExample}
                  className="px-6 py-2 border border-gray-300 rounded-md hover:bg-gray-50"
                >
                  Load Example
                </button>
                <button 
                  onClick={clearGoal}
                  className="px-6 py-2 border border-gray-300 rounded-md hover:bg-gray-50"
                >
                  Clear
                </button>
              </div>
            </div>
          </div>

          {/* Results Display */}
          {result && (
            <div className="bg-white rounded-lg shadow-lg p-8 mb-8">
              <div className="flex items-center mb-6">
                <div className="h-12 w-12 text-green-600 text-3xl mr-4">🎯</div>
                <div>
                  <h2 className="text-2xl font-bold text-gray-900">Generated Design</h2>
                  <p className="text-gray-600">AI-powered biological design ready for testing</p>
                </div>
              </div>
              
              <div className="grid md:grid-cols-2 gap-6">
                <div className="space-y-4">
                  <h3 className="text-lg font-semibold text-gray-900">Design Details</h3>
                  <div className="space-y-2">
                    <div className="flex justify-between">
                      <span className="text-gray-600">Target Protein:</span>
                      <span className="font-medium">{result.design.target_protein}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Host Organism:</span>
                      <span className="font-medium">{result.design.host_organism}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Expression System:</span>
                      <span className="font-medium">{result.design.expression_system}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Safety Level:</span>
                      <span className="font-medium">{result.design.safety_level}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Estimated Yield:</span>
                      <span className="font-medium">{result.design.estimated_yield}</span>
                    </div>
                  </div>
                </div>
                
                <div className="space-y-4">
                  <h3 className="text-lg font-semibold text-gray-900">Safety Assessment</h3>
                  <div className="space-y-2">
                    <div className="flex justify-between">
                      <span className="text-gray-600">Risk Level:</span>
                      <span className={`font-medium ${result.safety_assessment.risk_level === 'Low' ? 'text-green-600' : 'text-red-600'}`}>
                        {result.safety_assessment.risk_level}
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Biosafety Level:</span>
                      <span className="font-medium">{result.safety_assessment.biosafety_level}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Toxicity:</span>
                      <span className="font-medium">{result.safety_assessment.toxicity_assessment}</span>
                    </div>
                  </div>
                </div>
              </div>
              
              <div className="mt-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-3">Design Notes</h3>
                <ul className="list-disc list-inside space-y-1 text-gray-600">
                  {result.design.design_notes.map((note: string, index: number) => (
                    <li key={index}>{note}</li>
                  ))}
                </ul>
              </div>
              
              <div className="mt-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-3">Recommendations</h3>
                <ul className="list-disc list-inside space-y-1 text-gray-600">
                  {result.recommendations.map((rec: string, index: number) => (
                    <li key={index}>{rec}</li>
                  ))}
                </ul>
              </div>
            </div>
          )}

          {/* Simulation Section */}
          <div className="bg-white rounded-lg shadow-lg p-8 mb-8">
            <div className="flex items-center mb-6">
              <div className="h-12 w-12 text-green-600 text-3xl mr-4">⚡</div>
              <div>
                <h2 className="text-2xl font-bold text-gray-900">In-Silico Simulations</h2>
                <p className="text-gray-600">Run structure predictions and metabolic analysis</p>
              </div>
            </div>
            
            {result && (
              <div className="mb-6">
                <button 
                  onClick={handleRunSimulation}
                  disabled={simulationLoading}
                  className="px-6 py-3 bg-green-600 text-white rounded-md hover:bg-green-700 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {simulationLoading ? 'Running Simulations...' : 'Run All Simulations'}
                </button>
              </div>
            )}
            
            {simulationResult && (
              <div className="bg-green-50 border border-green-200 rounded-lg p-4 mb-4">
                <h3 className="font-semibold text-green-800 mb-2">Simulation Started</h3>
                <p className="text-green-700 text-sm">
                  Simulation ID: {simulationResult.simulation_id}
                </p>
                <p className="text-green-700 text-sm">
                  Status: {simulationResult.status}
                </p>
              </div>
            )}
            
            <div className="grid md:grid-cols-2 gap-6">
              <div className="border border-gray-200 rounded-lg p-4">
                <h3 className="font-semibold mb-2">Structure Prediction</h3>
                <p className="text-sm text-gray-600 mb-4">Predict 3D protein structure using ESMFold</p>
                <div className="text-xs text-gray-500">
                  Provider: ESMFold GPU Service
                </div>
              </div>
              
              <div className="border border-gray-200 rounded-lg p-4">
                <h3 className="font-semibold mb-2">Metabolic Analysis</h3>
                <p className="text-sm text-gray-600 mb-4">Analyze metabolic pathways using COBRApy</p>
                <div className="text-xs text-gray-500">
                  Provider: COBRApy with E. coli model
                </div>
              </div>
            </div>
          </div>

          {/* Wet-Lab Section */}
          <div className="bg-white rounded-lg shadow-lg p-8 mb-8">
            <div className="flex items-center mb-6">
              <div className="h-12 w-12 text-purple-600 text-3xl mr-4">☁️</div>
              <div>
                <h2 className="text-2xl font-bold text-gray-900">Wet-Lab Experiments</h2>
                <p className="text-gray-600">Dispatch experiments to automated lab providers</p>
              </div>
            </div>
            
            <div className="space-y-4">
              <div className="border border-gray-200 rounded-lg p-4">
                <h3 className="font-semibold mb-2">Available Providers</h3>
                <div className="grid md:grid-cols-3 gap-4">
                  <div className="text-center">
                    <div className="h-16 w-16 bg-blue-100 rounded-lg mx-auto mb-2 flex items-center justify-center">
                      <span className="text-2xl">🧬</span>
                    </div>
                    <p className="text-sm font-medium">Emerald Cloud Lab</p>
                    <p className="text-xs text-gray-500">Automated synthesis</p>
                  </div>
                  <div className="text-center">
                    <div className="h-16 w-16 bg-green-100 rounded-lg mx-auto mb-2 flex items-center justify-center">
                      <span className="text-2xl">⚗️</span>
                    </div>
                    <p className="text-sm font-medium">Strateos</p>
                    <p className="text-xs text-gray-500">High-throughput</p>
                  </div>
                  <div className="text-center">
                    <div className="h-16 w-16 bg-purple-100 rounded-lg mx-auto mb-2 flex items-center justify-center">
                      <span className="text-2xl">🔬</span>
                    </div>
                    <p className="text-sm font-medium">Custom Lab</p>
                    <p className="text-xs text-gray-500">Your facility</p>
                  </div>
                </div>
              </div>
              
              {result && (
                <div className="space-y-4">
                  <button 
                    onClick={handleRunExperiment}
                    disabled={experimentLoading}
                    className="px-6 py-3 bg-purple-600 text-white rounded-md hover:bg-purple-700 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {experimentLoading ? 'Submitting Experiment...' : 'Schedule Experiment'}
                  </button>
                  
                  {experimentResult && (
                    <div className="bg-purple-50 border border-purple-200 rounded-lg p-4">
                      <h3 className="font-semibold text-purple-800 mb-2">Experiment Submitted</h3>
                      <p className="text-purple-700 text-sm">
                        Experiment ID: {experimentResult.experiment_id}
                      </p>
                      <p className="text-purple-700 text-sm">
                        Vendor Job ID: {experimentResult.vendor_job_id}
                      </p>
                      <p className="text-purple-700 text-sm">
                        Status: {experimentResult.status}
                      </p>
                      {experimentResult.safety_approval_required && (
                        <p className="text-orange-700 text-sm font-medium">
                          ⚠️ Safety approval required before execution
                        </p>
                      )}
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>

          {/* Results Section */}
          <div className="bg-white rounded-lg shadow-lg p-8">
            <div className="flex items-center mb-6">
              <div className="h-12 w-12 text-orange-600 text-3xl mr-4">📊</div>
              <div>
                <h2 className="text-2xl font-bold text-gray-900">Results & Analytics</h2>
                <p className="text-gray-600">View experiment results and iterate on designs</p>
              </div>
            </div>
            
            <div className="text-center py-12">
              <div className="h-24 w-24 bg-gray-100 rounded-lg mx-auto mb-4 flex items-center justify-center">
                <span className="text-4xl text-gray-400">📈</span>
              </div>
              <p className="text-gray-500">No experiments yet. Start by creating a design above!</p>
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}
