'use client';

import { useState } from 'react';
import { FileText, X } from 'lucide-react';
import type { RetrievedChunk } from '@/lib/types';
import { clsx } from 'clsx';

interface SourceCitationProps {
  chunk: RetrievedChunk;
  index: number;
}

export function SourceCitation({ chunk, index }: SourceCitationProps) {
  const [isExpanded, setIsExpanded] = useState(false);

  const location = chunk.chapter_title || (chunk.page_number ? `Page ${chunk.page_number}` : 'Unknown location');

  return (
    <>
      <button
        onClick={() => setIsExpanded(true)}
        className={clsx(
          'px-2 py-1 rounded text-xs flex items-center gap-1 transition-colors',
          'bg-gray-200 hover:bg-gray-300 text-gray-700'
        )}
      >
        <FileText className="w-3 h-3" />
        <span>[{index}] {location}</span>
      </button>

      {/* Modal */}
      {isExpanded && (
        <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl shadow-xl max-w-2xl w-full max-h-[80vh] overflow-hidden">
            <div className="p-4 border-b border-gray-200 flex items-center justify-between">
              <div>
                <h3 className="font-semibold text-gray-900">Source Citation</h3>
                <p className="text-sm text-gray-500">{location}</p>
              </div>
              <button
                onClick={() => setIsExpanded(false)}
                className="p-1 hover:bg-gray-100 rounded"
              >
                <X className="w-5 h-5 text-gray-500" />
              </button>
            </div>

            <div className="p-4 overflow-y-auto max-h-[60vh]">
              <div className="prose prose-sm max-w-none">
                <blockquote className="border-l-4 border-socrates-gold pl-4 italic text-gray-700">
                  {chunk.content}
                </blockquote>
              </div>

              <div className="mt-4 flex items-center gap-4 text-xs text-gray-500">
                {chunk.page_number && (
                  <span>Page {chunk.page_number}</span>
                )}
                <span>
                  Relevance: {(chunk.relevance_score * 100).toFixed(0)}%
                </span>
                {chunk.raptor_level > 0 && (
                  <span className="px-1.5 py-0.5 bg-purple-100 text-purple-700 rounded">
                    Summary Level {chunk.raptor_level}
                  </span>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
