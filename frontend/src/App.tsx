import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import Home from './pages/Home'
import NewRun from './pages/NewRun'
import RunDetails from './pages/RunDetails'

const queryClient = new QueryClient()

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <Router>
        <div className="min-h-screen bg-gray-50">
          <nav className="bg-white shadow-sm">
            <div className="max-w-7xl mx-auto px-4 py-4">
              <div className="flex items-center justify-between">
                <Link to="/" className="text-2xl font-bold text-indigo-600">
                  AutoML Platform
                </Link>
                <div className="space-x-4">
                  <Link to="/" className="text-gray-600 hover:text-gray-900">
                    Home
                  </Link>
                  <Link to="/new-run" className="text-gray-600 hover:text-gray-900">
                    New Run
                  </Link>
                </div>
              </div>
            </div>
          </nav>
          
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/new-run" element={<NewRun />} />
            <Route path="/runs/:runId" element={<RunDetails />} />
          </Routes>
        </div>
      </Router>
    </QueryClientProvider>
  )
}

export default App
