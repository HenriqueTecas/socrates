'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { BookLibrary } from '@/components/books/BookLibrary';
import { BookOpen, MessageSquare, Brain } from 'lucide-react';

export default function HomePage() {
  const router = useRouter();
  const [selectedBookId, setSelectedBookId] = useState<string | undefined>();

  const handleSelectBook = (bookId: string) => {
    setSelectedBookId(bookId);
    router.push(`/books/${bookId}`);
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-socrates-gold/20 rounded-lg">
              <Brain className="w-6 h-6 text-socrates-gold" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-gray-900">Socrates</h1>
              <p className="text-sm text-gray-500">AI Book Discussion Partner</p>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 py-8">
        <div className="grid lg:grid-cols-2 gap-8">
          {/* Library Section */}
          <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
            <BookLibrary
              selectedBookId={selectedBookId}
              onSelectBook={handleSelectBook}
            />
          </div>

          {/* Welcome Section */}
          <div className="space-y-6">
            <div className="bg-gradient-to-br from-socrates-gold/10 to-socrates-olive/10 rounded-xl p-8 border border-socrates-gold/20">
              <h2 className="text-2xl font-bold text-gray-900 mb-4">
                Philosophical Discussion, Not Summary
              </h2>
              <p className="text-gray-700 mb-6">
                Socrates goes beyond simple book summaries to enable genuine philosophical
                discussion through Socratic dialogue. Upload a book and explore its
                intellectual framework together.
              </p>

              <div className="space-y-4">
                <div className="flex items-start gap-3">
                  <div className="p-2 bg-white rounded-lg shadow-sm">
                    <BookOpen className="w-5 h-5 text-primary-600" />
                  </div>
                  <div>
                    <h3 className="font-semibold text-gray-900">
                      Deep Framework Extraction
                    </h3>
                    <p className="text-sm text-gray-600">
                      Automatically extracts core thesis, key arguments, worldview
                      assumptions, and internal tensions.
                    </p>
                  </div>
                </div>

                <div className="flex items-start gap-3">
                  <div className="p-2 bg-white rounded-lg shadow-sm">
                    <MessageSquare className="w-5 h-5 text-socrates-gold" />
                  </div>
                  <div>
                    <h3 className="font-semibold text-gray-900">
                      Socratic Dialogue
                    </h3>
                    <p className="text-sm text-gray-600">
                      Engage with an AI that pushes you to examine assumptions,
                      not just recall facts.
                    </p>
                  </div>
                </div>

                <div className="flex items-start gap-3">
                  <div className="p-2 bg-white rounded-lg shadow-sm">
                    <Brain className="w-5 h-5 text-purple-600" />
                  </div>
                  <div>
                    <h3 className="font-semibold text-gray-900">
                      Multi-Level Understanding
                    </h3>
                    <p className="text-sm text-gray-600">
                      RAPTOR hierarchical retrieval provides both detailed passages
                      and high-level synthesis.
                    </p>
                  </div>
                </div>
              </div>
            </div>

            {/* Quick Start */}
            <div className="bg-white rounded-xl p-6 border border-gray-200 shadow-sm">
              <h3 className="font-semibold text-gray-900 mb-3">Getting Started</h3>
              <ol className="space-y-2 text-sm text-gray-600">
                <li className="flex items-start gap-2">
                  <span className="w-5 h-5 rounded-full bg-primary-100 text-primary-600 flex items-center justify-center flex-shrink-0 text-xs font-medium">
                    1
                  </span>
                  <span>Upload a PDF or EPUB book</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="w-5 h-5 rounded-full bg-primary-100 text-primary-600 flex items-center justify-center flex-shrink-0 text-xs font-medium">
                    2
                  </span>
                  <span>Wait for processing and framework extraction</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="w-5 h-5 rounded-full bg-primary-100 text-primary-600 flex items-center justify-center flex-shrink-0 text-xs font-medium">
                    3
                  </span>
                  <span>Click on a completed book to start discussing</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="w-5 h-5 rounded-full bg-primary-100 text-primary-600 flex items-center justify-center flex-shrink-0 text-xs font-medium">
                    4
                  </span>
                  <span>Ask about assumptions, arguments, or tensions</span>
                </li>
              </ol>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
