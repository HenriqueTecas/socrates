'use client';

import { useEffect, useRef, useState } from 'react';
import { MessageBubble, StreamingMessage } from './MessageBubble';
import { ChatInput } from './ChatInput';
import { BranchSelector, CreateBranchDialog } from './BranchSelector';
import { useChat, useConversation } from '@/hooks/useChat';
import { Loader2, MessageSquare, Plus } from 'lucide-react';
import type { Book } from '@/lib/types';
import { clsx } from 'clsx';

interface ChatInterfaceProps {
  book: Book;
}

export function ChatInterface({ book }: ChatInterfaceProps) {
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const [branchDialogOpen, setBranchDialogOpen] = useState(false);
  const [branchMessageId, setBranchMessageId] = useState<string | null>(null);

  const {
    conversation,
    conversations,
    loading: conversationLoading,
    loadConversations,
    loadConversation,
    createConversation,
    createBranch,
    switchBranch,
  } = useConversation(book.id);

  const {
    messages,
    isLoading,
    isStreaming,
    streamingContent,
    sources,
    error,
    loadMessages,
    sendMessage,
    stopStreaming,
  } = useChat(conversation?.id || null);

  // Load conversations on mount
  useEffect(() => {
    loadConversations();
  }, [loadConversations]);

  // Load first conversation or create one
  useEffect(() => {
    if (!conversationLoading && conversations.length > 0 && !conversation) {
      loadConversation(conversations[0].id);
    }
  }, [conversations, conversation, conversationLoading, loadConversation]);

  // Load messages when conversation changes
  useEffect(() => {
    if (conversation?.active_branch_id) {
      loadMessages(conversation.active_branch_id);
    }
  }, [conversation?.id, conversation?.active_branch_id, loadMessages]);

  // Auto-scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, streamingContent]);

  const handleNewConversation = async () => {
    const newConversation = await createConversation();
    if (newConversation) {
      loadConversation(newConversation.id);
    }
  };

  const handleBranch = (messageId: string) => {
    setBranchMessageId(messageId);
    setBranchDialogOpen(true);
  };

  const handleCreateBranch = async (name: string) => {
    if (branchMessageId) {
      const branch = await createBranch(branchMessageId, name);
      if (branch) {
        await switchBranch(branch.id);
        loadMessages(branch.id);
      }
    }
    setBranchMessageId(null);
  };

  const handleSwitchBranch = async (branchId: string) => {
    await switchBranch(branchId);
    loadMessages(branchId);
  };

  if (conversationLoading && !conversation) {
    return (
      <div className="h-full flex items-center justify-center">
        <Loader2 className="w-8 h-8 animate-spin text-gray-400" />
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="p-4 border-b border-gray-200 flex items-center justify-between">
        <div className="flex items-center gap-4">
          <div>
            <h2 className="font-semibold text-gray-900">{book.title}</h2>
            {book.author && (
              <p className="text-sm text-gray-500">by {book.author}</p>
            )}
          </div>
        </div>

        <div className="flex items-center gap-2">
          {conversation && (
            <BranchSelector
              branches={conversation.branches}
              activeBranchId={conversation.active_branch_id}
              onSwitchBranch={handleSwitchBranch}
            />
          )}

          <button
            onClick={handleNewConversation}
            className="flex items-center gap-1 px-3 py-1.5 bg-primary-600 text-white rounded-lg text-sm hover:bg-primary-700"
          >
            <Plus className="w-4 h-4" />
            New Discussion
          </button>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-6">
        {isLoading && messages.length === 0 ? (
          <div className="flex items-center justify-center py-8">
            <Loader2 className="w-8 h-8 animate-spin text-gray-400" />
          </div>
        ) : messages.length === 0 ? (
          <div className="text-center py-12">
            <MessageSquare className="w-12 h-12 mx-auto text-gray-300 mb-4" />
            <h3 className="text-lg font-medium text-gray-700 mb-2">
              Start a Philosophical Discussion
            </h3>
            <p className="text-gray-500 max-w-md mx-auto">
              Ask about the book's central thesis, explore its assumptions, or challenge its arguments.
              I'll engage with you as a Socratic discussion partner.
            </p>
            <div className="mt-6 flex flex-wrap justify-center gap-2">
              {[
                "What are the book's key assumptions?",
                "What's the strongest argument?",
                "Where does the author contradict themselves?",
              ].map((suggestion) => (
                <button
                  key={suggestion}
                  onClick={() => sendMessage(suggestion)}
                  className="px-3 py-1.5 bg-gray-100 hover:bg-gray-200 rounded-full text-sm text-gray-700"
                >
                  {suggestion}
                </button>
              ))}
            </div>
          </div>
        ) : (
          <>
            {messages.map((message) => (
              <MessageBubble
                key={message.id}
                message={message}
                onBranch={message.role === 'assistant' ? handleBranch : undefined}
              />
            ))}

            {isStreaming && (
              <StreamingMessage content={streamingContent} sources={sources} />
            )}
          </>
        )}

        {error && (
          <div className="p-4 bg-red-50 text-red-700 rounded-lg">
            {error}
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div className="p-4 border-t border-gray-200">
        <ChatInput
          onSend={(msg) => sendMessage(msg, conversation?.active_branch_id || undefined)}
          onStop={stopStreaming}
          disabled={!conversation}
          isStreaming={isStreaming}
          placeholder={`Discuss "${book.title}"...`}
        />
      </div>

      {/* Branch Dialog */}
      <CreateBranchDialog
        isOpen={branchDialogOpen}
        onClose={() => {
          setBranchDialogOpen(false);
          setBranchMessageId(null);
        }}
        onCreateBranch={handleCreateBranch}
      />
    </div>
  );
}
