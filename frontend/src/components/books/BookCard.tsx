'use client';

import { Book, FileText, Loader2, CheckCircle, XCircle, Clock } from 'lucide-react';
import type { BookListItem, ProcessingStatus } from '@/lib/types';
import { clsx } from 'clsx';

interface BookCardProps {
  book: BookListItem;
  onClick?: () => void;
  selected?: boolean;
}

const statusConfig: Record<ProcessingStatus, { icon: React.ReactNode; color: string; text: string }> = {
  pending: {
    icon: <Clock className="w-4 h-4" />,
    color: 'text-yellow-600',
    text: 'Pending',
  },
  processing: {
    icon: <Loader2 className="w-4 h-4 animate-spin" />,
    color: 'text-blue-600',
    text: 'Processing',
  },
  extracting_framework: {
    icon: <Loader2 className="w-4 h-4 animate-spin" />,
    color: 'text-purple-600',
    text: 'Extracting Framework',
  },
  completed: {
    icon: <CheckCircle className="w-4 h-4" />,
    color: 'text-green-600',
    text: 'Ready',
  },
  failed: {
    icon: <XCircle className="w-4 h-4" />,
    color: 'text-red-600',
    text: 'Failed',
  },
};

export function BookCard({ book, onClick, selected }: BookCardProps) {
  const status = statusConfig[book.processing_status];
  const FileIcon = book.file_type === 'pdf' ? FileText : Book;

  return (
    <div
      className={clsx(
        'p-4 rounded-lg border cursor-pointer transition-all hover:shadow-md',
        selected
          ? 'border-primary-500 bg-primary-50 shadow-md'
          : 'border-gray-200 bg-white hover:border-gray-300'
      )}
      onClick={onClick}
    >
      <div className="flex items-start gap-3">
        <div className="p-2 rounded-lg bg-gray-100">
          <FileIcon className="w-6 h-6 text-gray-600" />
        </div>
        <div className="flex-1 min-w-0">
          <h3 className="font-semibold text-gray-900 truncate">{book.title}</h3>
          {book.author && (
            <p className="text-sm text-gray-600 truncate">by {book.author}</p>
          )}
          <div className={clsx('flex items-center gap-1 mt-2 text-sm', status.color)}>
            {status.icon}
            <span>{status.text}</span>
          </div>
        </div>
      </div>
    </div>
  );
}
