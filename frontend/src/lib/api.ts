import type {
  Book,
  BookListItem,
  IntellectualFramework,
  Conversation,
  ConversationWithBranches,
  Branch,
  Message,
  ChatResponse,
  StreamEvent,
} from './types';

const API_BASE = '/api';

async function fetchJson<T>(url: string, options?: RequestInit): Promise<T> {
  const response = await fetch(url, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  });

  if (!response.ok) {
    const error = await response.text();
    throw new Error(error || `HTTP error! status: ${response.status}`);
  }

  return response.json();
}

// Books API
export const booksApi = {
  async upload(file: File, title?: string, author?: string): Promise<Book> {
    const formData = new FormData();
    formData.append('file', file);
    if (title) formData.append('title', title);
    if (author) formData.append('author', author);

    const response = await fetch(`${API_BASE}/books/upload`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      throw new Error(`Upload failed: ${response.statusText}`);
    }

    return response.json();
  },

  async list(): Promise<BookListItem[]> {
    return fetchJson<BookListItem[]>(`${API_BASE}/books`);
  },

  async get(id: string): Promise<Book> {
    return fetchJson<Book>(`${API_BASE}/books/${id}`);
  },

  async getStatus(id: string): Promise<{ book_id: string; status: string }> {
    return fetchJson(`${API_BASE}/books/${id}/status`);
  },

  async getFramework(id: string): Promise<IntellectualFramework> {
    return fetchJson<IntellectualFramework>(`${API_BASE}/books/${id}/framework`);
  },

  async delete(id: string): Promise<void> {
    await fetchJson(`${API_BASE}/books/${id}`, { method: 'DELETE' });
  },
};

// Conversations API
export const conversationsApi = {
  async create(bookId: string, title?: string): Promise<Conversation> {
    return fetchJson<Conversation>(`${API_BASE}/conversations`, {
      method: 'POST',
      body: JSON.stringify({ book_id: bookId, title }),
    });
  },

  async list(bookId?: string): Promise<Conversation[]> {
    const url = bookId
      ? `${API_BASE}/conversations?book_id=${bookId}`
      : `${API_BASE}/conversations`;
    return fetchJson<Conversation[]>(url);
  },

  async get(id: string): Promise<ConversationWithBranches> {
    return fetchJson<ConversationWithBranches>(`${API_BASE}/conversations/${id}`);
  },

  async getMessages(id: string, branchId?: string): Promise<Message[]> {
    const url = branchId
      ? `${API_BASE}/conversations/${id}/messages?branch_id=${branchId}`
      : `${API_BASE}/conversations/${id}/messages`;
    return fetchJson<Message[]>(url);
  },

  async createBranch(
    conversationId: string,
    branchPointMessageId: string,
    name?: string
  ): Promise<Branch> {
    return fetchJson<Branch>(`${API_BASE}/conversations/${conversationId}/branches`, {
      method: 'POST',
      body: JSON.stringify({
        branch_point_message_id: branchPointMessageId,
        name,
      }),
    });
  },

  async switchBranch(conversationId: string, branchId: string): Promise<void> {
    await fetchJson(
      `${API_BASE}/conversations/${conversationId}/active-branch/${branchId}`,
      { method: 'PUT' }
    );
  },
};

// Chat API
export const chatApi = {
  async sendMessage(
    conversationId: string,
    content: string,
    branchId?: string
  ): Promise<ChatResponse> {
    return fetchJson<ChatResponse>(`${API_BASE}/chat/${conversationId}/message`, {
      method: 'POST',
      body: JSON.stringify({ content, branch_id: branchId }),
    });
  },

  async *sendMessageStream(
    conversationId: string,
    content: string,
    branchId?: string
  ): AsyncGenerator<StreamEvent> {
    const response = await fetch(`${API_BASE}/chat/${conversationId}/message/stream`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ content, branch_id: branchId }),
    });

    if (!response.ok) {
      throw new Error(`Stream failed: ${response.statusText}`);
    }

    const reader = response.body?.getReader();
    if (!reader) throw new Error('No response body');

    const decoder = new TextDecoder();
    let buffer = '';

    try {
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });

        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const event = JSON.parse(line.slice(6)) as StreamEvent;
              yield event;
            } catch {
              // Ignore parse errors
            }
          }
        }
      }
    } finally {
      reader.releaseLock();
    }
  },
};
