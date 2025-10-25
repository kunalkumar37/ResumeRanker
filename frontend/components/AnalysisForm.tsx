import { useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { Upload, FileText, X } from 'lucide-react'
import toast from 'react-hot-toast'

interface AnalysisFormProps {
  onAnalyze: (formData: FormData) => Promise<void>
  isAnalyzing: boolean
}

export default function AnalysisForm({ onAnalyze, isAnalyzing }: AnalysisFormProps) {
  const [jdText, setJdText] = useState('')
  const [resumeText, setResumeText] = useState('')
  const [jdFile, setJdFile] = useState<File | null>(null)
  const [resumeFile, setResumeFile] = useState<File | null>(null)
  const [storeData, setStoreData] = useState(false)

  const onJdDrop = (acceptedFiles: File[]) => {
    if (acceptedFiles.length > 0) {
      setJdFile(acceptedFiles[0])
      setJdText('') // Clear text when file is uploaded
    }
  }

  const onResumeDrop = (acceptedFiles: File[]) => {
    if (acceptedFiles.length > 0) {
      setResumeFile(acceptedFiles[0])
      setResumeText('') // Clear text when file is uploaded
    }
  }

  const { getRootProps: getJdRootProps, getInputProps: getJdInputProps, isDragActive: isJdDragActive } = useDropzone({
    onDrop: onJdDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'text/plain': ['.txt']
    },
    maxFiles: 1
  })

  const { getRootProps: getResumeRootProps, getInputProps: getResumeInputProps, isDragActive: isResumeDragActive } = useDropzone({
    onDrop: onResumeDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'text/plain': ['.txt']
    },
    maxFiles: 1
  })

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!jdText && !jdFile) {
      toast.error('Please provide a job description')
      return
    }
    
    if (!resumeText && !resumeFile) {
      toast.error('Please provide a resume')
      return
    }

    const formData = new FormData()
    
    if (jdText) formData.append('jd_text', jdText)
    if (jdFile) formData.append('jd_file', jdFile)
    if (resumeText) formData.append('resume_text', resumeText)
    if (resumeFile) formData.append('resume_file', resumeFile)
    
    formData.append('options', JSON.stringify({
      store: storeData,
      language: 'en'
    }))

    await onAnalyze(formData)
  }

  const removeJdFile = () => {
    setJdFile(null)
  }

  const removeResumeFile = () => {
    setResumeFile(null)
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-8">
      {/* Job Description Section */}
      <div className="card">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Job Description</h3>
        
        {!jdFile ? (
          <div className="space-y-4">
            <div
              {...getJdRootProps()}
              className={`border-2 border-dashed rounded-lg p-6 text-center cursor-pointer transition-colors ${
                isJdDragActive 
                  ? 'border-primary-500 bg-primary-50' 
                  : 'border-gray-300 hover:border-gray-400'
              }`}
            >
              <input {...getJdInputProps()} />
              <Upload className="h-8 w-8 text-gray-400 mx-auto mb-2" />
              <p className="text-gray-600">
                {isJdDragActive 
                  ? 'Drop the job description file here...' 
                  : 'Drag & drop a job description file here, or click to select'
                }
              </p>
              <p className="text-sm text-gray-500 mt-1">
                Supports PDF, DOCX, and TXT files
              </p>
            </div>
            
            <div className="text-center text-gray-500">or</div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Paste Job Description Text
              </label>
              <textarea
                value={jdText}
                onChange={(e) => setJdText(e.target.value)}
                className="textarea-field"
                rows={6}
                placeholder="Paste the job description text here..."
              />
            </div>
          </div>
        ) : (
          <div className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
            <div className="flex items-center">
              <FileText className="h-5 w-5 text-gray-500 mr-3" />
              <span className="text-gray-700">{jdFile.name}</span>
            </div>
            <button
              type="button"
              onClick={removeJdFile}
              className="text-gray-500 hover:text-gray-700"
            >
              <X className="h-5 w-5" />
            </button>
          </div>
        )}
      </div>

      {/* Resume Section */}
      <div className="card">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Resume</h3>
        
        {!resumeFile ? (
          <div className="space-y-4">
            <div
              {...getResumeRootProps()}
              className={`border-2 border-dashed rounded-lg p-6 text-center cursor-pointer transition-colors ${
                isResumeDragActive 
                  ? 'border-primary-500 bg-primary-50' 
                  : 'border-gray-300 hover:border-gray-400'
              }`}
            >
              <input {...getResumeInputProps()} />
              <Upload className="h-8 w-8 text-gray-400 mx-auto mb-2" />
              <p className="text-gray-600">
                {isResumeDragActive 
                  ? 'Drop the resume file here...' 
                  : 'Drag & drop a resume file here, or click to select'
                }
              </p>
              <p className="text-sm text-gray-500 mt-1">
                Supports PDF, DOCX, and TXT files
              </p>
            </div>
            
            <div className="text-center text-gray-500">or</div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Paste Resume Text
              </label>
              <textarea
                value={resumeText}
                onChange={(e) => setResumeText(e.target.value)}
                className="textarea-field"
                rows={6}
                placeholder="Paste your resume text here..."
              />
            </div>
          </div>
        ) : (
          <div className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
            <div className="flex items-center">
              <FileText className="h-5 w-5 text-gray-500 mr-3" />
              <span className="text-gray-700">{resumeFile.name}</span>
            </div>
            <button
              type="button"
              onClick={removeResumeFile}
              className="text-gray-500 hover:text-gray-700"
            >
              <X className="h-5 w-5" />
            </button>
          </div>
        )}
      </div>

      {/* Privacy Options */}
      <div className="card">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Privacy Options</h3>
        <div className="flex items-start">
          <input
            type="checkbox"
            id="store-data"
            checked={storeData}
            onChange={(e) => setStoreData(e.target.checked)}
            className="mt-1 h-4 w-4 text-primary-600 focus:ring-primary-500 border-gray-300 rounded"
          />
          <label htmlFor="store-data" className="ml-3 text-sm text-gray-700">
            <span className="font-medium">Opt-in to store anonymized data</span>
            <p className="text-gray-500 mt-1">
              Help us improve the product by storing anonymized parsed data (skills, experience, scores). 
              Your raw resume text will never be stored without explicit consent.
            </p>
          </label>
        </div>
      </div>

      {/* Submit Button */}
      <div className="text-center">
        <button
          type="submit"
          disabled={isAnalyzing}
          className="btn-primary text-lg px-8 py-3 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {isAnalyzing ? (
            <div className="flex items-center">
              <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white mr-2"></div>
              Analyzing...
            </div>
          ) : (
            'Analyze Resume Match'
          )}
        </button>
      </div>
    </form>
  )
}
