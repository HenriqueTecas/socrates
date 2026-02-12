'use client';

import { useBooks } from '@/hooks/useBook';
import { BookCard } from './BookCard';
import { BookUploader } from './BookUploader';
import { Loader2, BookOpen } from 'lucide-react';

interface BookLibraryProps {
  selectedBookId?: string;
  onSelectBook: (bookId: string) => void;
}

export function BookLibrary({ selectedBookId, onSelectBook }: BookLibraryProps) {
  const { books, loading, error, refetch } = useBooks();

  return (
    <div className="h-full flex flex-col">
      <div className="p-4 border-b border-gray-200">
        <h2 className="text-xl font-semibold text-gray-900 flex items-center gap-2">
          <BookOpen className="w-5 h-5" />
          Library
        </h2>
      </div>

      <div className="flex-1 overflow-y-auto p-4">
        <div className="mb-6">
          <BookUploader onUploadComplete={refetch} />
        </div>

        {loading && books.length === 0 ? (
          <div className="flex items-center justify-center py-8">
            <Loader2 className="w-8 h-8 animate-spin text-gray-400" />
          </div>
        ) : error ? (
          <div className="p-4 bg-red-50 text-red-700 rounded-lg">
            {error}
          </div>
        ) : books.length === 0 ? (
          <div className="text-center py-8 text-gray-500">
            <BookOpen className="w-12 h-12 mx-auto mb-2 opacity-50" />
            <p>No books in your library yet.</p>
            <p className="text-sm">Upload a book to get started.</p>
          </div>
        ) : (
          <div className="space-y-3">
            <h3 className="text-sm font-medium text-gray-500 uppercase tracking-wider">
              Your Books
            </h3>
            {books.map((book) => (
              <BookCard
                key={book.id}
                book={book}
                selected={book.id === selectedBookId}
                onClick={() => book.processing_status === 'completed' && onSelectBook(book.id)}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
