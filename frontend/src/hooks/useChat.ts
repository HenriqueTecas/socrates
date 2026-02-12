'use client';

import { useState, useCallback, useRef } from 'react';
import { chatApi, conversationsApi } from '@/lib/api';
import type {
  Message,
  Conversation,
  ConversationWithBranches,
  Branch,
  RetrievedChunk,
  StreamEvent,
} from '@/lib/types';

interface ChatState {
  messages: Message[];
  isLoading: boolean;
  isStreaming: boolean;
  streamingContent: string;
  sources: RetrievedChunk[];
  error: string | null;
}

export function useChat(conversationId: string | null) {
  const [state, setState] = useState<ChatState>({
    messages: [],
    isLoading: false,
    isStreaming: false,
    streamingContent: '',
    sources: [],
    error: null,
  });

  const abortControllerRef = useRef<AbortController | null>(null);

  const loadMessages = useCallback(async (branchId?: string) => {
    if (!conversationId) return;

    try {
      setState((prev) => ({ ...prev, isLoading: true, error: null }));
      const messages = await conversationsApi.getMessages(conversationId, branchId);
      setState((prev) => ({ ...prev, messages, isLoading: false }));
    } catch (err) {
      setState((prev) => ({
        ...prev,
        isLoading: false,
        error: err instanceof Error ? err.message : 'Failed to load messages',
      }));
    }
  }, [conversationId]);

  const sendMessage = useCallback(
    async (content: string, branchId?: string) => {
      if (!conversationId || !content.trim()) return;

      // Add user message optimistically
      const userMessage: Message = {
        id: `temp-${Date.now()}`,
        conversation_id: conversationId,
        branch_id: branchId || '',
        role: 'user',
        content,
        created_at: new Date().toISOString(),
      };

      setState((prev) => ({
        ...prev,
        messages: [...prev.messages, userMessage],
        isStreaming: true,
        streamingContent: '',
        sources: [],
        error: null,
      }));

      try {
        // Use streaming API
        for await (const event of chatApi.sendMessageStream(
          conversationId,
          content,
          branchId
        )) {
          if (event.type === 'sources') {
            setState((prev) => ({ ...prev, sources: event.chunks }));
          } else if (event.type === 'content') {
            setState((prev) => ({
              ...prev,
              streamingContent: prev.streamingContent + event.content,
            }));
          } else if (event.type === 'done') {
            // Replace streaming content with final message
            const assistantMessage: Message = {
              id: event.message_id,
              conversation_id: conversationId,
              branch_id: branchId || '',
              role: 'assistant',
              content: state.streamingContent,
              retrieved_chunks: state.sources,
              created_at: new Date().toISOString(),
            };

            setState((prev) => ({
              ...prev,
              messages: [...prev.messages, assistantMessage],
              isStreaming: false,
              streamingContent: '',
            }));
          } else if (event.type === 'error') {
            throw new Error(event.error);
          }
        }
      } catch (err) {
        setState((prev) => ({
          ...prev,
          isStreaming: false,
          error: err instanceof Error ? err.message : 'Failed to send message',
        }));
      }
    },
    [conversationId, state.sources, state.streamingContent]
  );

  const stopStreaming = useCallback(() => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      abortControllerRef.current = null;
    }
    setState((prev) => ({ ...prev, isStreaming: false }));
  }, []);

  const clearError = useCallback(() => {
    setState((prev) => ({ ...prev, error: null }));
  }, []);

  return {
    ...state,
    loadMessages,
    sendMessage,
    stopStreaming,
    clearError,
  };
}

export function useConversation(bookId: string | null) {
  const [conversation, setConversation] = useState<ConversationWithBranches | null>(null);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadConversations = useCallback(async () => {
    if (!bookId) return;

    try {
      setLoading(true);
      const data = await conversationsApi.list(bookId);
      setConversations(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load conversations');
    } finally {
      setLoading(false);
    }
  }, [bookId]);

  const loadConversation = useCallback(async (conversationId: string) => {
    try {
      setLoading(true);
      const data = await conversationsApi.get(conversationId);
      setConversation(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load conversation');
    } finally {
      setLoading(false);
    }
  }, []);

  const createConversation = useCallback(
    async (title?: string): Promise<Conversation | null> => {
      if (!bookId) return null;

      try {
        setLoading(true);
        const newConversation = await conversationsApi.create(bookId, title);
        setConversations((prev) => [newConversation, ...prev]);
        return newConversation;
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to create conversation');
        return null;
      } finally {
        setLoading(false);
      }
    },
    [bookId]
  );

  const createBranch = useCallback(
    async (messageId: string, name?: string): Promise<Branch | null> => {
      if (!conversation) return null;

      try {
        const branch = await conversationsApi.createBranch(conversation.id, messageId, name);
        setConversation((prev) =>
          prev ? { ...prev, branches: [...prev.branches, branch] } : null
        );
        return branch;
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to create branch');
        return null;
      }
    },
    [conversation]
  );

  const switchBranch = useCallback(
    async (branchId: string) => {
      if (!conversation) return;

      try {
        await conversationsApi.switchBranch(conversation.id, branchId);
        setConversation((prev) =>
          prev ? { ...prev, active_branch_id: branchId } : null
        );
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to switch branch');
      }
    },
    [conversation]
  );

  return {
    conversation,
    conversations,
    loading,
    error,
    loadConversations,
    loadConversation,
    createConversation,
    createBranch,
    switchBranch,
  };
}
