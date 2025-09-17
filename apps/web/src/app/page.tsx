import Link from 'next/link'

export default function HomePage() {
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
              <Link href="/login" className="px-4 py-2 border border-gray-300 rounded hover:bg-gray-50">
                Login
              </Link>
              <Link href="/projects" className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700">
                Get Started
              </Link>
            </nav>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="py-20">
        <div className="container mx-auto px-4 text-center">
          <h1 className="text-5xl font-bold text-gray-900 mb-6">
            AWS for Biology
          </h1>
          <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
            Transform biological goals into reality with AI-powered design, 
            in-silico simulations, and automated wet-lab experiments.
          </p>
          <div className="flex justify-center space-x-4">
            <Link href="/projects" className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 text-lg">
              Start Building
            </Link>
            <Link href="/docs" className="px-6 py-3 border border-gray-300 rounded-lg hover:bg-gray-50 text-lg">
              Learn More
            </Link>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 bg-white">
        <div className="container mx-auto px-4">
          <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">
            Complete Synthetic Biology Platform
          </h2>
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            <div className="bg-white p-6 rounded-lg shadow-md border">
              <div className="mb-4">
                <div className="h-12 w-12 text-blue-600 mb-4 text-2xl">🧪</div>
                <h3 className="text-xl font-semibold mb-2">Text-to-Design</h3>
                <p className="text-gray-600 mb-4">
                  Describe your biological goal in plain English and get AI-generated designs
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-600">
                  "Create a protein that produces insulin" → Complete design with constraints, 
                  host selection, and safety assessment.
                </p>
              </div>
            </div>

            <div className="bg-white p-6 rounded-lg shadow-md border">
              <div className="mb-4">
                <div className="h-12 w-12 text-green-600 mb-4 text-2xl">⚡</div>
                <h3 className="text-xl font-semibold mb-2">In-Silico Simulations</h3>
                <p className="text-gray-600 mb-4">
                  Run structure predictions, metabolic flux analysis, and stability checks
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-600">
                  Validate designs before lab work with state-of-the-art computational tools 
                  and AI models.
                </p>
              </div>
            </div>

            <div className="bg-white p-6 rounded-lg shadow-md border">
              <div className="mb-4">
                <div className="h-12 w-12 text-purple-600 mb-4 text-2xl">☁️</div>
                <h3 className="text-xl font-semibold mb-2">Wet-Lab Automation</h3>
                <p className="text-gray-600 mb-4">
                  Dispatch experiments to automated lab providers with real-time tracking
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-600">
                  Send validated designs to Emerald Cloud Lab, Strateos, or other providers 
                  for automated execution.
                </p>
              </div>
            </div>

            <div className="bg-white p-6 rounded-lg shadow-md border">
              <div className="mb-4">
                <div className="h-12 w-12 text-orange-600 mb-4 text-2xl">📊</div>
                <h3 className="text-xl font-semibold mb-2">Results & Analytics</h3>
                <p className="text-gray-600 mb-4">
                  Visualize results, track lineage, and iterate with AI suggestions
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-600">
                  Comprehensive dashboards showing experiment results, success rates, 
                  and optimization recommendations.
                </p>
              </div>
            </div>

            <div className="bg-white p-6 rounded-lg shadow-md border">
              <div className="mb-4">
                <div className="h-12 w-12 text-red-600 mb-4 text-2xl">🛡️</div>
                <h3 className="text-xl font-semibold mb-2">Safety & Compliance</h3>
                <p className="text-gray-600 mb-4">
                  Built-in biosecurity screening and compliance tracking
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-600">
                  Automatic safety assessment, risk flagging, and audit logging for 
                  responsible innovation.
                </p>
              </div>
            </div>

            <div className="bg-white p-6 rounded-lg shadow-md border">
              <div className="mb-4">
                <div className="h-12 w-12 text-teal-600 mb-4 text-2xl">🧬</div>
                <h3 className="text-xl font-semibold mb-2">Design Marketplace</h3>
                <p className="text-gray-600 mb-4">
                  Share successful designs and discover proven solutions
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-600">
                  Optional marketplace for sharing validated designs and accessing 
                  community-verified solutions.
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Safety Notice */}
      <section className="py-12 bg-yellow-50 border-t border-yellow-200">
        <div className="container mx-auto px-4 text-center">
          <div className="flex items-center justify-center mb-4">
            <div className="h-8 w-8 text-yellow-600 mr-2 text-2xl">🛡️</div>
            <h3 className="text-xl font-semibold text-yellow-800">Safety First</h3>
          </div>
          <p className="text-yellow-700 max-w-4xl mx-auto">
            SynBio Cloud prioritizes biosecurity and responsible innovation. All designs are 
            automatically screened for safety risks, and detailed wet-lab protocols are never 
            exposed to end users. We maintain strict compliance with biosafety guidelines and 
            provide comprehensive audit trails for all activities.
          </p>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-900 text-white py-12">
        <div className="container mx-auto px-4">
          <div className="grid md:grid-cols-4 gap-8">
            <div>
              <div className="flex items-center space-x-2 mb-4">
                <div className="h-6 w-6 text-2xl">🧬</div>
                <span className="text-xl font-bold">SynBio Cloud</span>
              </div>
              <p className="text-gray-400">
                The complete platform for synthetic biology innovation.
              </p>
            </div>
            <div>
              <h4 className="font-semibold mb-4">Platform</h4>
              <ul className="space-y-2 text-gray-400">
                <li><Link href="/features" className="hover:text-white">Features</Link></li>
                <li><Link href="/pricing" className="hover:text-white">Pricing</Link></li>
                <li><Link href="/docs" className="hover:text-white">Documentation</Link></li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold mb-4">Resources</h4>
              <ul className="space-y-2 text-gray-400">
                <li><Link href="/blog" className="hover:text-white">Blog</Link></li>
                <li><Link href="/community" className="hover:text-white">Community</Link></li>
                <li><Link href="/support" className="hover:text-white">Support</Link></li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold mb-4">Legal</h4>
              <ul className="space-y-2 text-gray-400">
                <li><Link href="/privacy" className="hover:text-white">Privacy</Link></li>
                <li><Link href="/terms" className="hover:text-white">Terms</Link></li>
                <li><Link href="/safety" className="hover:text-white">Safety Policy</Link></li>
              </ul>
            </div>
          </div>
          <div className="border-t border-gray-800 mt-8 pt-8 text-center text-gray-400">
            <p>&copy; 2024 SynBio Cloud. All rights reserved.</p>
          </div>
        </div>
      </footer>
    </div>
  )
}
