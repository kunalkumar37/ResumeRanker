import { useState, useEffect } from 'react'
import Head from 'next/head'
import { useRouter } from 'next/router'
import { ArrowLeft, Download, ThumbsUp, ThumbsDown, CheckCircle, XCircle, AlertCircle } from 'lucide-react'
import toast from 'react-hot-toast'

interface AnalysisResult {
  job: {
    raw_text: string
    parsed: {
      title: string
      skills: string[]
      min_experience_years: number
      must_have_skills: string[]
      nice_to_have: string[]
    }
  }
  resume: {
    raw_text: string
    parsed: {
      name: string
      contacts: { email?: string; phone?: string }
      experience_years: number
      skills: string[]
      jobs: Array<{ title: string; company: string; start: string; end: string }>
      education: Array<{ degree: string; field: string; year: string }>
    }
  }
  scores: {
    tfidf_similarity: number
    semantic_similarity: number
    must_have_match_score: number
    experience_match_score: number
    skills_coverage: number
    final_score: number
  }
  selection_probability: {
    percent: number
    bucket: string
    confidence: number
    explanation: string
  }
  highlights: {
    matched_keywords: string[]
    missing_keywords: string[]
    recommended_phrases: string[]
  }
  metadata: {
    processing_time_ms: number
    model_versions: { embedding: string; tfidf: string }
  }
}

export default function Results() {
  const router = useRouter()
  const [result, setResult] = useState<AnalysisResult | null>(null)
  const [showDetails, setShowDetails] = useState(false)
  const [feedback, setFeedback] = useState({ rating: '', comments: '' })

  useEffect(() => {
    const storedResult = sessionStorage.getItem('analysisResult')
    if (storedResult) {
      setResult(JSON.parse(storedResult))
    } else {
      router.push('/')
    }
  }, [router])

  const handleDownloadReport = async () => {
    if (!result) return
    
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_BASE_URL}/api/v1/download-report`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(result),
      })

      if (!response.ok) {
        throw new Error('Failed to generate report')
      }

      const blob = await response.blob()
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = 'ats-score-report.pdf'
      document.body.appendChild(a)
      a.click()
      window.URL.revokeObjectURL(url)
      document.body.removeChild(a)
      
      toast.success('Report downloaded successfully!')
    } catch (error) {
      console.error('Download error:', error)
      toast.error('Failed to download report')
    }
  }

  const handleFeedback = async () => {
    if (!result || !feedback.rating) return
    
    try {
      await fetch(`${process.env.NEXT_PUBLIC_API_BASE_URL}/api/v1/feedback`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          score: result.scores.final_score,
          rating: feedback.rating,
          comments: feedback.comments,
          timestamp: new Date().toISOString(),
          consent: true
        }),
      })
      
      toast.success('Thank you for your feedback!')
      setFeedback({ rating: '', comments: '' })
    } catch (error) {
      console.error('Feedback error:', error)
      toast.error('Failed to submit feedback')
    }
  }

  if (!result) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading results...</p>
        </div>
      </div>
    )
  }

  const getScoreColor = (score: number) => {
    if (score >= 80) return 'text-success-600'
    if (score >= 60) return 'text-yellow-600'
    return 'text-danger-600'
  }

  const getBucketColor = (bucket: string) => {
    switch (bucket) {
      case 'High': return 'bg-success-100 text-success-800'
      case 'Medium': return 'bg-yellow-100 text-yellow-800'
      case 'Low': return 'bg-danger-100 text-danger-800'
      default: return 'bg-gray-100 text-gray-800'
    }
  }

  return (
    <>
      <Head>
        <title>Analysis Results - ATS-Score</title>
        <meta name="description" content="Your resume analysis results with detailed scoring and recommendations." />
      </Head>

      <div className="min-h-screen bg-gray-50">
        {/* Header */}
        <header className="bg-white shadow-sm border-b">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex items-center py-4">
              <button
                onClick={() => router.push('/')}
                className="flex items-center text-gray-600 hover:text-gray-900 mr-4"
              >
                <ArrowLeft className="h-5 w-5 mr-2" />
                Back to Analysis
              </button>
              <h1 className="text-2xl font-bold text-gray-900">Analysis Results</h1>
            </div>
          </div>
        </header>

        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          {/* Summary Card */}
          <div className="card mb-8">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              {/* Score Section */}
              <div className="text-center">
                <h2 className="text-3xl font-bold text-gray-900 mb-2">Final ATS Score</h2>
                <div className={`text-6xl font-bold mb-4 ${getScoreColor(result.scores.final_score)}`}>
                  {result.scores.final_score}
                </div>
                <div className="text-2xl text-gray-600">out of 100</div>
              </div>

              {/* Selection Probability */}
              <div className="text-center">
                <h2 className="text-3xl font-bold text-gray-900 mb-2">Selection Probability</h2>
                <div className="text-4xl font-bold text-gray-900 mb-2">
                  {result.selection_probability.percent}%
                </div>
                <div className={`inline-block px-4 py-2 rounded-full text-sm font-medium ${getBucketColor(result.selection_probability.bucket)}`}>
                  {result.selection_probability.bucket} Confidence
                </div>
                <p className="text-gray-600 mt-4 text-sm">
                  {result.selection_probability.explanation}
                </p>
              </div>
            </div>

            {/* Processing Info */}
            <div className="mt-6 pt-6 border-t border-gray-200">
              <div className="flex justify-between items-center text-sm text-gray-500">
                <span>Processing time: {result.metadata.processing_time_ms}ms</span>
                <span>Models: {result.metadata.model_versions.embedding}, {result.metadata.model_versions.tfidf}</span>
              </div>
            </div>
          </div>

          {/* Match Highlights */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
            {/* Matched Skills */}
            <div className="card">
              <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
                <CheckCircle className="h-5 w-5 text-success-600 mr-2" />
                Matched Skills ({result.highlights.matched_keywords.length})
              </h3>
              <div className="flex flex-wrap gap-2">
                {result.highlights.matched_keywords.map((skill, index) => (
                  <span
                    key={index}
                    className="bg-success-100 text-success-800 px-3 py-1 rounded-full text-sm"
                  >
                    {skill}
                  </span>
                ))}
              </div>
            </div>

            {/* Missing Skills */}
            <div className="card">
              <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
                <XCircle className="h-5 w-5 text-danger-600 mr-2" />
                Missing Skills ({result.highlights.missing_keywords.length})
              </h3>
              <div className="flex flex-wrap gap-2">
                {result.highlights.missing_keywords.map((skill, index) => (
                  <span
                    key={index}
                    className="bg-danger-100 text-danger-800 px-3 py-1 rounded-full text-sm"
                  >
                    {skill}
                  </span>
                ))}
              </div>
            </div>
          </div>

          {/* Detailed Breakdown */}
          <div className="card mb-8">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-lg font-semibold text-gray-900">Detailed Breakdown</h3>
              <button
                onClick={() => setShowDetails(!showDetails)}
                className="text-primary-600 hover:text-primary-700 font-medium"
              >
                {showDetails ? 'Hide Details' : 'Show Details'}
              </button>
            </div>

            {showDetails && (
              <div className="space-y-4">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="bg-gray-50 p-4 rounded-lg">
                    <h4 className="font-medium text-gray-900 mb-2">TF-IDF Similarity</h4>
                    <div className="text-2xl font-bold text-gray-900">
                      {(result.scores.tfidf_similarity * 100).toFixed(1)}%
                    </div>
                  </div>
                  <div className="bg-gray-50 p-4 rounded-lg">
                    <h4 className="font-medium text-gray-900 mb-2">Semantic Similarity</h4>
                    <div className="text-2xl font-bold text-gray-900">
                      {(result.scores.semantic_similarity * 100).toFixed(1)}%
                    </div>
                  </div>
                  <div className="bg-gray-50 p-4 rounded-lg">
                    <h4 className="font-medium text-gray-900 mb-2">Skills Coverage</h4>
                    <div className="text-2xl font-bold text-gray-900">
                      {(result.scores.skills_coverage * 100).toFixed(1)}%
                    </div>
                  </div>
                  <div className="bg-gray-50 p-4 rounded-lg">
                    <h4 className="font-medium text-gray-900 mb-2">Experience Match</h4>
                    <div className="text-2xl font-bold text-gray-900">
                      {(result.scores.experience_match_score * 100).toFixed(1)}%
                    </div>
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* Recommendations */}
          <div className="card mb-8">
            <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
              <AlertCircle className="h-5 w-5 text-yellow-600 mr-2" />
              Actionable Recommendations
            </h3>
            <div className="space-y-3">
              {result.highlights.recommended_phrases.map((rec, index) => (
                <div key={index} className="flex items-start">
                  <span className="bg-primary-100 text-primary-800 text-sm font-medium px-2 py-1 rounded-full mr-3 mt-1">
                    {index + 1}
                  </span>
                  <p className="text-gray-700">{rec}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Actions */}
          <div className="flex flex-col sm:flex-row gap-4 mb-8">
            <button
              onClick={handleDownloadReport}
              className="btn-primary flex items-center justify-center"
            >
              <Download className="h-5 w-5 mr-2" />
              Download PDF Report
            </button>
            <button
              onClick={() => router.push('/')}
              className="btn-secondary"
            >
              Analyze Another Resume
            </button>
          </div>

          {/* Feedback Section */}
          <div className="card">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Help Us Improve</h3>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  How would you rate this analysis?
                </label>
                <div className="flex gap-4">
                  <button
                    onClick={() => setFeedback({ ...feedback, rating: 'positive' })}
                    className={`flex items-center px-4 py-2 rounded-lg border ${
                      feedback.rating === 'positive' 
                        ? 'border-success-500 bg-success-50 text-success-700' 
                        : 'border-gray-300 hover:border-gray-400'
                    }`}
                  >
                    <ThumbsUp className="h-5 w-5 mr-2" />
                    Helpful
                  </button>
                  <button
                    onClick={() => setFeedback({ ...feedback, rating: 'negative' })}
                    className={`flex items-center px-4 py-2 rounded-lg border ${
                      feedback.rating === 'negative' 
                        ? 'border-danger-500 bg-danger-50 text-danger-700' 
                        : 'border-gray-300 hover:border-gray-400'
                    }`}
                  >
                    <ThumbsDown className="h-5 w-5 mr-2" />
                    Not Helpful
                  </button>
                </div>
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Additional Comments (Optional)
                </label>
                <textarea
                  value={feedback.comments}
                  onChange={(e) => setFeedback({ ...feedback, comments: e.target.value })}
                  className="textarea-field"
                  rows={3}
                  placeholder="Share your thoughts about the analysis..."
                />
              </div>
              
              <button
                onClick={handleFeedback}
                disabled={!feedback.rating}
                className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
              >
                Submit Feedback
              </button>
            </div>
          </div>
        </main>
      </div>
    </>
  )
}
