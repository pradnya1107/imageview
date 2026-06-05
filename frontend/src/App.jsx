import { useState } from 'react'
import axios from 'axios'
import './App.css'

function App() {
  const [selectedFile, setSelectedFile] = useState(null)
  const [imagePreview, setImagePreview] = useState(null)
  const [suggestions, setSuggestions] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleFileChange = (e) => {
    const file = e.target.files[0]
    if (file) {
      setSelectedFile(file)
      const reader = new FileReader()
      reader.onload = (event) => {
        setImagePreview(event.target.result)
      }
      reader.readAsDataURL(file)
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!selectedFile) return

    setLoading(true)
    setError('')
    setSuggestions(null)

    const formData = new FormData()
    formData.append('file', selectedFile)

    try {
      const response = await axios.post('http://localhost:8001/analyze-image', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })
      setSuggestions(response.data)
    } catch (err) {
      if (err.response && err.response.data && err.response.data.detail) {
        setError(err.response.data.detail)
      } else {
        setError('Failed to get suggestions. Please check your network connection and try again.')
      }
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app">
      <div className="container">
        <h1>AI Media Suggestions</h1>
        <p className="subtitle">Upload an image and get songs, captions, and hashtags!</p>

        <form onSubmit={handleSubmit} className="upload-form">
          <div className="file-input-wrapper">
            <input
              type="file"
              accept="image/*"
              onChange={handleFileChange}
              id="file-input"
              className="file-input"
            />
            <label htmlFor="file-input" className="file-label">
              {selectedFile ? selectedFile.name : 'Choose an image'}
            </label>
          </div>

          {imagePreview && (
            <div className="image-preview">
              <img src={imagePreview} alt="Preview" />
            </div>
          )}

          <button type="submit" disabled={!selectedFile || loading} className="submit-button">
            {loading ? 'Analyzing...' : 'Get Suggestions'}
          </button>
        </form>

        {error && <p className="error">{error}</p>}

        {suggestions && (
          <div className="suggestions">
            <div className="suggestion-section">
              <h2>🎵 Suggested Songs</h2>
              <ul>
                {suggestions.songs.map((song, index) => (
                  <li key={index}>{song}</li>
                ))}
              </ul>
            </div>

            <div className="suggestion-section">
              <h2>✍️ Suggested Captions</h2>
              <ul>
                {suggestions.captions.map((caption, index) => (
                  <li key={index}>{caption}</li>
                ))}
              </ul>
            </div>

            <div className="suggestion-section">
              <h2>#️⃣ Suggested Hashtags</h2>
              <ul>
                {suggestions.hashtags.map((hashtag, index) => (
                  <li key={index}>{hashtag}</li>
                ))}
              </ul>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default App
