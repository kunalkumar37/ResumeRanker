import { useDropzone } from 'react-dropzone'
import { Upload, FileText, X } from 'lucide-react'

interface FileUploadProps {
  onFileSelect: (file: File | null) => void
  selectedFile: File | null
  accept: Record<string, string[]>
  label: string
  description: string
}

export default function FileUpload({ onFileSelect, selectedFile, accept, label, description }: FileUploadProps) {
  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop: (acceptedFiles) => {
      if (acceptedFiles.length > 0) {
        onFileSelect(acceptedFiles[0])
      }
    },
    accept,
    maxFiles: 1
  })

  const removeFile = () => {
    onFileSelect(null)
  }

  if (selectedFile) {
    return (
      <div className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
        <div className="flex items-center">
          <FileText className="h-5 w-5 text-gray-500 mr-3" />
          <span className="text-gray-700">{selectedFile.name}</span>
        </div>
        <button
          type="button"
          onClick={removeFile}
          className="text-gray-500 hover:text-gray-700"
        >
          <X className="h-5 w-5" />
        </button>
      </div>
    )
  }

  return (
    <div
      {...getRootProps()}
      className={`border-2 border-dashed rounded-lg p-6 text-center cursor-pointer transition-colors ${
        isDragActive 
          ? 'border-primary-500 bg-primary-50' 
          : 'border-gray-300 hover:border-gray-400'
      }`}
    >
      <input {...getInputProps()} />
      <Upload className="h-8 w-8 text-gray-400 mx-auto mb-2" />
      <p className="text-gray-600 font-medium">{label}</p>
      <p className="text-sm text-gray-500 mt-1">{description}</p>
    </div>
  )
}
