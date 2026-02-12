'use client';

import { useState, useEffect, useCallback } from 'react';
import { booksApi } from '@/lib/api';
import type { Book, BookListItem, IntellectualFramework } from '@/lib/types';

export function useBooks() {
  const [books, setBooks] = useState<BookListItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchBooks = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await booksApi.list();
      setBooks(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch books');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchBooks();
  }, [fetchBooks]);

  return { books, loading, error, refetch: fetchBooks };
}

export function useBook(bookId: string | null) {
  const [book, setBook] = useState<Book | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!bookId) {
      setBook(null);
      return;
    }

    const fetchBook = async () => {
      try {
        setLoading(true);
        setError(null);
        const data = await booksApi.get(bookId);
        setBook(data);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to fetch book');
      } finally {
        setLoading(false);
      }
    };

    fetchBook();
  }, [bookId]);

  return { book, loading, error };
}

export function useBookStatus(bookId: string | null) {
  const [status, setStatus] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!bookId) {
      setStatus(null);
      return;
    }

    let intervalId: NodeJS.Timeout;

    const checkStatus = async () => {
      try {
        const data = await booksApi.getStatus(bookId);
        setStatus(data.status);

        // Stop polling if processing is complete or failed
        if (data.status === 'completed' || data.status === 'failed') {
          clearInterval(intervalId);
        }
      } catch {
        // Ignore errors during polling
      }
    };

    setLoading(true);
    checkStatus().then(() => setLoading(false));

    // Poll every 2 seconds
    intervalId = setInterval(checkStatus, 2000);

    return () => clearInterval(intervalId);
  }, [bookId]);

  return { status, loading };
}

export function useFramework(bookId: string | null) {
  const [framework, setFramework] = useState<IntellectualFramework | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!bookId) {
      setFramework(null);
      return;
    }

    const fetchFramework = async () => {
      try {
        setLoading(true);
        setError(null);
        const data = await booksApi.getFramework(bookId);
        setFramework(data);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to fetch framework');
      } finally {
        setLoading(false);
      }
    };

    fetchFramework();
  }, [bookId]);

  return { framework, loading, error };
}

export function useUploadBook() {
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const upload = async (file: File, title?: string, author?: string): Promise<Book | null> => {
    try {
      setUploading(true);
      setError(null);
      const book = await booksApi.upload(file, title, author);
      return book;
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to upload book');
      return null;
    } finally {
      setUploading(false);
    }
  };

  return { upload, uploading, error };
}
