'use client';

import { useState, useEffect } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { ArrowLeft, BookOpen, Brain, MessageSquare, Loader2 } from 'lucide-react';
import { useBook, useFramework, useBookStatus } from '@/hooks/useBook';
import { ChatInterface } from '@/components/chat/ChatInterface';
import { FrameworkView } from '@/components/framework/FrameworkView';
import { clsx } from 'clsx';

type TabType = 'chat' | 'framework';

export default function BookPage() {
  const params = useParams();
  const router = useRouter();
  const bookId = params.id as string;

  const [activeTab, setActiveTab] = useState<TabType>('chat');

  const { book, loading: bookLoading, error: bookError } = useBook(bookId);
  const { framework, loading: frameworkLoading, error: frameworkError } = useFramework(bookId);
  const { status } = useBookStatus(bookId);

  // Redirect if book is not ready
  useEffect(() => {
    if (book && book.processing_status !== 'completed') {
      router.push('/');
    }
  }, [book, router]);

  if (bookLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <Loader2 className="w-8 h-8 animate-spin text-gray-400" />
      </div>
    );
  }

  if (bookError || !book) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <p className="text-red-600 mb-4">{bookError || 'Book not found'}</p>
          <button
            onClick={() => router.push('/')}
            className="text-primary-600 hover:underline"
          >
            Return to Library
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="h-screen flex flex-col bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 flex-shrink-0">
        <div className="px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <button
              onClick={() => router.push('/')}
              className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
            >
              <ArrowLeft className="w-5 h-5 text-gray-600" />
            </button>

            <div className="flex items-center gap-3">
              <div className="p-2 bg-socrates-gold/20 rounded-lg">
                <Brain className="w-5 h-5 text-socrates-gold" />
              </div>
              <div>
                <h1 className="font-semibold text-gray-900">{book.title}</h1>
                {book.author && (
                  <p className="text-sm text-gray-500">by {book.author}</p>
                )}
              </div>
            </div>
          </div>

          {/* Tab Switcher */}
          <div className="flex items-center gap-1 p-1 bg-gray-100 rounded-lg">
            <button
              onClick={() => setActiveTab('chat')}
              className={clsx(
                'flex items-center gap-2 px-4 py-2 rounded-md text-sm font-medium transition-colors',
                activeTab === 'chat'
                  ? 'bg-white text-gray-900 shadow-sm'
                  : 'text-gray-600 hover:text-gray-900'
              )}
            >
              <MessageSquare className="w-4 h-4" />
              Discussion
            </button>
            <button
              onClick={() => setActiveTab('framework')}
              className={clsx(
                'flex items-center gap-2 px-4 py-2 rounded-md text-sm font-medium transition-colors',
                activeTab === 'framework'
                  ? 'bg-white text-gray-900 shadow-sm'
                  : 'text-gray-600 hover:text-gray-900'
              )}
            >
              <BookOpen className="w-4 h-4" />
              Framework
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 overflow-hidden">
        {activeTab === 'chat' ? (
          <div className="h-full bg-white">
            <ChatInterface book={book} />
          </div>
        ) : (
          <div className="h-full overflow-y-auto p-6">
            <div className="max-w-4xl mx-auto">
              {frameworkLoading ? (
                <div className="flex items-center justify-center py-12">
                  <Loader2 className="w-8 h-8 animate-spin text-gray-400" />
                </div>
              ) : frameworkError ? (
                <div className="p-4 bg-red-50 text-red-700 rounded-lg">
                  {frameworkError}
                </div>
              ) : framework ? (
                <FrameworkView framework={framework} />
              ) : (
                <div className="text-center py-12 text-gray-500">
                  Framework not available
                </div>
              )}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
