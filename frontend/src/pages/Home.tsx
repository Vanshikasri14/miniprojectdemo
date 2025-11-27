/**
 * Home page component
 */

import { Link } from 'react-router-dom';

export default function Home() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="max-w-7xl mx-auto px-4 py-16">
        <div className="text-center mb-12">
          <h1 className="text-5xl font-bold text-gray-900 mb-4">
            Agentic AutoML Platform
          </h1>
          <p className="text-xl text-gray-600 mb-8">
            No-code machine learning powered by intelligent AI agents
          </p>
          <Link
            to="/new-run"
            className="inline-block bg-indigo-600 text-white px-8 py-3 rounded-lg font-semibold hover:bg-indigo-700 transition"
          >
            Create New ML Run
          </Link>
        </div>

        <div className="grid md:grid-cols-3 gap-8 mt-16">
          <FeatureCard
            title="Intelligent Problem Understanding"
            description="AI agents parse your problem statement and automatically determine the best ML approach"
            icon="🧠"
          />
          <FeatureCard
            title="Automated Dataset Discovery"
            description="Search across Kaggle, HuggingFace, and UCI repositories with intelligent ranking"
            icon="🔍"
          />
          <FeatureCard
            title="End-to-End Automation"
            description="From data preprocessing to model deployment, fully automated ML pipeline"
            icon="⚡"
          />
        </div>

        <div className="mt-16 bg-white rounded-lg shadow-lg p-8">
          <h2 className="text-2xl font-bold mb-4">How It Works</h2>
          <div className="space-y-4">
            <Step number={1} text="Describe your ML problem in natural language" />
            <Step number={2} text="AI agents find and prepare the best dataset" />
            <Step number={3} text="AutoML trains and evaluates multiple models" />
            <Step number={4} text="Deploy your model to Azure with one click" />
          </div>
        </div>
      </div>
    </div>
  );
}

function FeatureCard({ title, description, icon }: { title: string; description: string; icon: string }) {
  return (
    <div className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition">
      <div className="text-4xl mb-4">{icon}</div>
      <h3 className="text-xl font-semibold mb-2">{title}</h3>
      <p className="text-gray-600">{description}</p>
    </div>
  );
}

function Step({ number, text }: { number: number; text: string }) {
  return (
    <div className="flex items-center space-x-4">
      <div className="flex-shrink-0 w-8 h-8 bg-indigo-600 text-white rounded-full flex items-center justify-center font-bold">
        {number}
      </div>
      <p className="text-gray-700">{text}</p>
    </div>
  );
}
