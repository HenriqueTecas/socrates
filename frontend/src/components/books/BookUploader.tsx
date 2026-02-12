'use client';

import { useState, useCallback } from 'react';
import { Upload, FileText, Book, X, Loader2 } from 'lucide-react';
import { useUploadBook } from '@/hooks/useBook';
import { clsx } from 'clsx';

interface BookUploaderProps {
  onUploadComplete?: () => void;
}

export function BookUploader({ onUploadComplete }: BookUploaderProps) {
  const [isDragging, setIsDragging] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [title, setTitle] = useState('');
  const [author, setAuthor] = useState('');
  const { upload, uploading, error } = useUploadBook();

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  }, []);

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  }, []);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);

    const file = e.dataTransfer.files[0];
    if (file && (file.name.endsWith('.pdf') || file.name.endsWith('.epub'))) {
      setSelectedFile(file);
      // Set default title from filename
      setTitle(file.name.replace(/\.(pdf|epub)$/i, ''));
    }
  }, []);

  const handleFileSelect = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setSelectedFile(file);
      setTitle(file.name.replace(/\.(pdf|epub)$/i, ''));
    }
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedFile) return;

    const book = await upload(selectedFile, title || undefined, author || undefined);
    if (book) {
      setSelectedFile(null);
      setTitle('');
      setAuthor('');
      onUploadComplete?.();
    }
  };

  const clearFile = () => {
    setSelectedFile(null);
    setTitle('');
    setAuthor('');
  };

  if (selectedFile) {
    const FileIcon = selectedFile.name.endsWith('.pdf') ? FileText : Book;

    return (
      <div className="p-6 bg-white rounded-xl border border-gray-200 shadow-sm">
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="flex items-center gap-3 p-3 bg-gray-50 rounded-lg">
            <FileIcon className="w-8 h-8 text-gray-600" />
            <div className="flex-1 min-w-0">
              <p className="font-medium text-gray-900 truncate">{selectedFile.name}</p>
              <p className="text-sm text-gray-500">
                {(selectedFile.size / 1024 / 1024).toFixed(2)} MB
              </p>
            </div>
            <button
              type="button"
              onClick={clearFile}
              className="p-1 hover:bg-gray-200 rounded"
              disabled={uploading}
            >
              <X className="w-5 h-5 text-gray-500" />
            </button>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Title
            </label>
            <input
              type="text"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              placeholder="Book title"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Author (optional)
            </label>
            <input
              type="text"
              value={author}
              onChange={(e) => setAuthor(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              placeholder="Author name"
            />
          </div>

          {error && (
            <div className="p-3 bg-red-50 text-red-700 rounded-lg text-sm">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={uploading}
            className={clsx(
              'w-full py-2 px-4 rounded-lg font-medium text-white',
              uploading
                ? 'bg-gray-400 cursor-not-allowed'
                : 'bg-primary-600 hover:bg-primary-700'
            )}
          >
            {uploading ? (
              <span className="flex items-center justify-center gap-2">
                <Loader2 className="w-5 h-5 animate-spin" />
                Uploading...
              </span>
            ) : (
              'Upload Book'
            )}
          </button>
        </form>
      </div>
    );
  }

  return (
    <div
      className={clsx(
        'p-8 border-2 border-dashed rounded-xl text-center transition-colors',
        isDragging
          ? 'border-primary-500 bg-primary-50'
          : 'border-gray-300 bg-gray-50 hover:border-gray-400'
      )}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
    >
      <Upload className="w-12 h-12 mx-auto text-gray-400 mb-4" />
      <h3 className="text-lg font-medium text-gray-900 mb-1">
        Upload a Book
      </h3>
      <p className="text-gray-600 mb-4">
        Drag and drop a PDF or EPUB file, or click to select
      </p>
      <label className="inline-block">
        <input
          type="file"
          className="hidden"
          accept=".pdf,.epub"
          onChange={handleFileSelect}
        />
        <span className="px-4 py-2 bg-primary-600 text-white rounded-lg cursor-pointer hover:bg-primary-700">
          Select File
        </span>
      </label>
    </div>
  );
}
