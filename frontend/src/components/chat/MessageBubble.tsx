'use client';

import { User, Bot, BookOpen, GitBranch } from 'lucide-react';
import type { Message, RetrievedChunk } from '@/lib/types';
import { SourceCitation } from './SourceCitation';
import { clsx } from 'clsx';

interface MessageBubbleProps {
  message: Message;
  onBranch?: (messageId: string) => void;
  showSources?: boolean;
}

export function MessageBubble({ message, onBranch, showSources = true }: MessageBubbleProps) {
  const isUser = message.role === 'user';

  return (
    <div className={clsx('flex gap-3', isUser ? 'flex-row-reverse' : 'flex-row')}>
      <div
        className={clsx(
          'flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center',
          isUser ? 'bg-primary-100' : 'bg-socrates-gold/20'
        )}
      >
        {isUser ? (
          <User className="w-4 h-4 text-primary-600" />
        ) : (
          <Bot className="w-4 h-4 text-socrates-gold" />
        )}
      </div>

      <div className={clsx('flex-1 max-w-[80%]', isUser ? 'text-right' : 'text-left')}>
        <div
          className={clsx(
            'inline-block p-4 rounded-2xl',
            isUser
              ? 'bg-primary-600 text-white rounded-tr-sm'
              : 'bg-gray-100 text-gray-900 rounded-tl-sm'
          )}
        >
          <div className="whitespace-pre-wrap">{message.content}</div>
        </div>

        {/* Sources */}
        {!isUser && showSources && message.retrieved_chunks && message.retrieved_chunks.length > 0 && (
          <div className="mt-2">
            <div className="flex items-center gap-1 text-xs text-gray-500 mb-1">
              <BookOpen className="w-3 h-3" />
              <span>Sources</span>
            </div>
            <div className="flex flex-wrap gap-2">
              {message.retrieved_chunks.slice(0, 3).map((chunk, i) => (
                <SourceCitation key={chunk.chunk_id} chunk={chunk} index={i + 1} />
              ))}
            </div>
          </div>
        )}

        {/* Branch button */}
        {!isUser && onBranch && (
          <button
            onClick={() => onBranch(message.id)}
            className="mt-2 flex items-center gap-1 text-xs text-gray-400 hover:text-gray-600 transition-colors"
          >
            <GitBranch className="w-3 h-3" />
            <span>Branch from here</span>
          </button>
        )}
      </div>
    </div>
  );
}

interface StreamingMessageProps {
  content: string;
  sources?: RetrievedChunk[];
}

export function StreamingMessage({ content, sources }: StreamingMessageProps) {
  return (
    <div className="flex gap-3">
      <div className="flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center bg-socrates-gold/20">
        <Bot className="w-4 h-4 text-socrates-gold" />
      </div>

      <div className="flex-1 max-w-[80%]">
        <div className="inline-block p-4 rounded-2xl bg-gray-100 text-gray-900 rounded-tl-sm">
          <div className="whitespace-pre-wrap">
            {content}
            <span className="inline-block w-2 h-4 bg-gray-400 animate-pulse ml-1" />
          </div>
        </div>

        {sources && sources.length > 0 && (
          <div className="mt-2">
            <div className="flex items-center gap-1 text-xs text-gray-500 mb-1">
              <BookOpen className="w-3 h-3" />
              <span>Sources</span>
            </div>
            <div className="flex flex-wrap gap-2">
              {sources.slice(0, 3).map((chunk, i) => (
                <SourceCitation key={chunk.chunk_id} chunk={chunk} index={i + 1} />
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
