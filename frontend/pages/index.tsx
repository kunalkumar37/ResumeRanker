import { useState } from 'react'
import Head from 'next/head'
import { useRouter } from 'next/router'
import { FileText, Upload, AlertCircle, Shield } from 'lucide-react'
import FileUpload from '../components/FileUpload'
import AnalysisForm from '../components/AnalysisForm'
import toast from 'react-hot-toast'

export default function Home() {
  const router = useRouter()
  const [isAnalyzing, setIsAnalyzing] = useState(false)

  const handleAnalyze = async (formData: FormData) => {
    setIsAnalyzing(true)
    
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_BASE_URL}/api/v1/analyze`, {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        throw new Error('Analysis failed')
      }

      const result = await response.json()
      
      // Store result in session storage for results page
      sessionStorage.setItem('analysisResult', JSON.stringify(result))
      
      // Navigate to results page
      router.push('/results')
      
    } catch (error) {
      console.error('Analysis error:', error)
      toast.error('Analysis failed. Please try again.')
    } finally {
      setIsAnalyzing(false)
    }
  }

  return (
    <>
      <Head>
        <title>ATS-Score - Free Resume Analysis Tool</title>
        <meta name="description" content="Get your resume analyzed against job descriptions with explainable ATS scores and actionable recommendations." />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <link rel="icon" href="/favicon.ico" />
      </Head>

      <div className="min-h-screen bg-gray-50">
        {/* Header */}
        <header className="bg-white shadow-sm border-b">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between items-center py-4">
              <div className="flex items-center">
                <FileText className="h-8 w-8 text-primary-600" />
                <h1 className="ml-2 text-2xl font-bold text-gray-900">ATS-Score</h1>
              </div>
              <div className="text-sm text-gray-500">
                Free Resume Analysis Tool
              </div>
            </div>
          </div>
        </header>

        {/* Main Content */}
        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {/* Hero Section */}
          <div className="text-center mb-12">
            <h2 className="text-4xl font-bold text-gray-900 mb-4">
              Analyze Your Resume Match
            </h2>
            <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
              Get an explainable ATS score (0-100) and selection probability estimate 
              with actionable recommendations to improve your resume.
            </p>
            
            {/* Privacy Notice */}
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-8 max-w-4xl mx-auto">
              <div className="flex items-start">
                <Shield className="h-5 w-5 text-blue-600 mt-0.5 mr-3 flex-shrink-0" />
                <div className="text-left">
                  <p className="text-sm text-blue-800">
                    <strong>Privacy-first:</strong> Your uploaded resume and job description are not stored by default. 
                    If you opt in to help us improve the product, only anonymized parsed data (skills, years of experience, scores) will be stored.
                  </p>
                </div>
              </div>
            </div>
          </div>

          {/* Analysis Form */}
          <div className="max-w-4xl mx-auto">
            <AnalysisForm 
              onAnalyze={handleAnalyze}
              isAnalyzing={isAnalyzing}
            />
          </div>

          {/* Features Section */}
          <div className="mt-16 grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="text-center">
              <div className="bg-primary-100 rounded-full w-16 h-16 flex items-center justify-center mx-auto mb-4">
                <FileText className="h-8 w-8 text-primary-600" />
              </div>
              <h3 className="text-lg font-semibold text-gray-900 mb-2">Multiple Formats</h3>
              <p className="text-gray-600">
                Upload PDF, DOCX, or paste text directly. We support all common resume formats.
              </p>
            </div>
            
            <div className="text-center">
              <div className="bg-success-100 rounded-full w-16 h-16 flex items-center justify-center mx-auto mb-4">
                <Upload className="h-8 w-8 text-success-600" />
              </div>
              <h3 className="text-lg font-semibold text-gray-900 mb-2">Explainable Scoring</h3>
              <p className="text-gray-600">
                Get detailed breakdowns of TF-IDF, semantic similarity, and skills matching.
              </p>
            </div>
            
            <div className="text-center">
              <div className="bg-yellow-100 rounded-full w-16 h-16 flex items-center justify-center mx-auto mb-4">
                <AlertCircle className="h-8 w-8 text-yellow-600" />
              </div>
              <h3 className="text-lg font-semibold text-gray-900 mb-2">Actionable Recommendations</h3>
              <p className="text-gray-600">
                Receive specific suggestions to improve your resume and increase your chances.
              </p>
            </div>
          </div>

          {/* Disclaimer */}
          <div className="mt-16 bg-gray-100 rounded-lg p-6">
            <div className="flex items-start">
              <AlertCircle className="h-5 w-5 text-gray-600 mt-0.5 mr-3 flex-shrink-0" />
              <div>
                <h3 className="text-sm font-semibold text-gray-900 mb-2">Disclaimer</h3>
                <p className="text-sm text-gray-700">
                  ATS-Score estimates matching probability using text-similarity heuristics and open-source models. 
                  It is not affiliated with any employer. Results are probabilistic and may be influenced by formatting and content.
                </p>
              </div>
            </div>
          </div>
        </main>

        {/* Footer */}
        <footer className="bg-white border-t mt-16">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
            <div className="text-center text-gray-500 text-sm">
              <p>&copy; 2024 ATS-Score. Free tool for resume analysis.</p>
            </div>
          </div>
        </footer>
      </div>
    </>
  )
}
