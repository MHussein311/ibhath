'use client';

import { useState } from 'react';
import axios from 'axios';

// Define a type for our search results for better code quality
type SearchResult = {
  id: number;
  file_name: string;
  score: number;
  snippet: string;
};

export default function Home() {
  const [file, setFile] = useState<File | null>(null);
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<SearchResult[]>([]);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  // State for loading indicators
  const [isUploading, setIsUploading] = useState(false);
  const [isSearching, setIsSearching] = useState(false);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  const handleUpload = async () => {
    if (!file) return;

    setIsUploading(true);
    setMessage('');
    setError('');

    const formData = new FormData();
    formData.append('file', file);

    try {
      // The URL points to our FastAPI backend
      const response = await axios.post('http://localhost:8000/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });
      setMessage(response.data.message);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'An error occurred during upload.');
    } finally {
      setIsUploading(false);
    }
  };

  const handleSearch = async () => {
    if (!query) return;

    setIsSearching(true);
    setResults([]);
    setMessage('');
    setError('');

    try {
      const response = await axios.get(`http://localhost:8000/search`, {
        params: { query },
      });
      setResults(response.data.results);

      if (response.data.results.length === 0) {
        setMessage('No results found for your query.');
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || 'An error occurred during search.');
    } finally {
      setIsSearching(false);
    }
  };

  return (
    <main className="flex min-h-screen flex-col items-center p-8 sm:p-12 md:p-24 bg-gray-50">
      <div className="w-full max-w-4xl">
        <header className="text-center mb-12">
          <h1 className="text-4xl md:text-5xl font-bold text-gray-800">Ibhath (ابحث)</h1>
          <p className="text-lg text-gray-600 mt-2">Arabic PDF Search Tool</p>
        </header>

        {/* Status Messages */}
        {message && (
          <div className="mb-6 p-3 text-center text-green-800 bg-green-100 rounded-md">
            {message}
          </div>
        )}
        {error && (
          <div className="mb-6 p-3 text-center text-red-800 bg-red-100 rounded-md">
            {error}
          </div>
        )}

        {/* Upload Section */}
        <section className="bg-white p-8 rounded-lg shadow-md mb-8">
          <h2 className="text-2xl font-semibold mb-4 text-gray-700">1. Upload a PDF</h2>
          <div className="flex flex-col sm:flex-row items-center gap-4">
            <input
              type="file"
              accept=".pdf"
              onChange={handleFileChange}
              className="block w-full text-sm text-slate-500 
                         file:mr-4 file:py-2 file:px-4 
                         file:rounded-full file:border-0 
                         file:text-sm file:font-semibold 
                         file:bg-violet-50 file:text-violet-700 
                         hover:file:bg-violet-100"
            />
            <button
              onClick={handleUpload}
              disabled={!file || isUploading}
              className="w-full sm:w-auto bg-blue-600 text-white py-2 px-6 rounded-md 
                         hover:bg-blue-700 disabled:bg-blue-300 transition-colors"
            >
              {isUploading ? 'Uploading...' : 'Upload'}
            </button>
          </div>
        </section>

        {/* Search Section */}
        <section className="bg-white p-8 rounded-lg shadow-md mb-8">
          <h2 className="text-2xl font-semibold mb-4 text-gray-700">2. Search Documents</h2>
          <div className="flex flex-col sm:flex-row items-center gap-4">
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="...اكتب كلمة البحث هنا"
              className="block w-full p-2 border border-gray-300 rounded-md 
                         focus:ring-2 focus:ring-indigo-500"
            />
            <button
              onClick={handleSearch}
              disabled={!query || isSearching}
              className="w-full sm:w-auto bg-green-600 text-white py-2 px-6 rounded-md 
                         hover:bg-green-700 disabled:bg-green-300 transition-colors"
            >
              {isSearching ? 'Searching...' : 'Search'}
            </button>
          </div>
        </section>

        {/* Results Section */}
        <section>
          <h2 className="text-2xl font-semibold mb-4 text-gray-700">Results</h2>
          <div className="space-y-4">
            {isSearching && <p className="text-gray-500">Loading results...</p>}
            {results.map((result) => (
              <div
                key={result.id}
                className="bg-white p-4 rounded-lg shadow-sm border border-gray-200"
              >
                <h3 className="font-bold text-indigo-700">{result.file_name}</h3>
                <p
                  className="text-gray-600 mt-1 text-sm"
                  dangerouslySetInnerHTML={{ __html: result.snippet }}
                ></p>
                <span className="text-xs text-gray-400">
                  Relevance: {result.score.toFixed(2)}
                </span>
              </div>
            ))}
          </div>
        </section>
      </div>
    </main>
  );
}
