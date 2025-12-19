import { useCallback, useRef } from 'react';

interface ApiClientOptions {
  baseURL?: string;
  timeout?: number;
  retries?: number;
  retryDelay?: number;
  headers?: Record<string, string>;
}

interface RequestOptions extends RequestInit {
  timeout?: number;
  retries?: number;
}

interface UseApiClientReturn {
  get: <T = any>(endpoint: string, options?: RequestOptions) => Promise<T>;
  post: <T = any>(endpoint: string, data?: any, options?: RequestOptions) => Promise<T>;
  put: <T = any>(endpoint: string, data?: any, options?: RequestOptions) => Promise<T>;
  patch: <T = any>(endpoint: string, data?: any, options?: RequestOptions) => Promise<T>;
  delete: <T = any>(endpoint: string, options?: RequestOptions) => Promise<T>;
  upload: <T = any>(endpoint: string, file: File, options?: RequestOptions) => Promise<T>;
  download: (endpoint: string, filename: string, options?: RequestOptions) => Promise<void>;
  setAuthToken: (token: string | null) => void;
  setBaseURL: (url: string) => void;
  isOnline: () => boolean;
}

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

export const useApiClient = (options: ApiClientOptions = {}): UseApiClientReturn => {
  const {
    baseURL = API_BASE_URL,
    timeout = 10000,
    retries = 3,
    retryDelay = 1000,
    headers: defaultHeaders = {}
  } = options;

  const authTokenRef = useRef<string | null>(null);
  const baseURLRef = useRef<string>(baseURL);

  // Create timeout promise
  const createTimeoutPromise = (timeoutMs: number): Promise<never> => {
    return new Promise((_, reject) => {
      setTimeout(() => reject(new Error('Request timeout')), timeoutMs);
    });
  };

  // Sleep utility
  const sleep = (ms: number): Promise<void> => {
    return new Promise(resolve => setTimeout(resolve, ms));
  };

  // Retry logic
  const retryRequest = async <T>(
    requestFn: () => Promise<T>,
    retriesLeft: number,
    delay: number
  ): Promise<T> => {
    try {
      return await requestFn();
    } catch (error) {
      if (retriesLeft > 0 && isRetryableError(error)) {
        await sleep(delay);
        return retryRequest(requestFn, retriesLeft - 1, delay * 2);
      }
      throw error;
    }
  };

  // Check if error is retryable
  const isRetryableError = (error: any): boolean => {
    // Network errors, 5xx server errors, timeout
    if (error.name === 'TypeError' || error.message.includes('fetch')) return true;
    if (error.message.includes('timeout')) return true;
    if (error.status >= 500) return true;
    return false;
  };

  // Build headers
  const buildHeaders = (additionalHeaders?: Record<string, string>): Record<string, string> => {
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
      ...defaultHeaders,
      ...additionalHeaders,
    };

    if (authTokenRef.current) {
      headers['Authorization'] = `Bearer ${authTokenRef.current}`;
    }

    return headers;
  };

  // Make request
  const makeRequest = async <T>(
    endpoint: string,
    options: RequestOptions = {}
  ): Promise<T> => {
    const {
      timeout: requestTimeout = timeout,
      retries: requestRetries = retries,
      headers: requestHeaders,
      ...fetchOptions
    } = options;

    const url = `${baseURLRef.current}${endpoint}`;
    const headers = buildHeaders(requestHeaders);

    const requestFn = async (): Promise<T> => {
      const response = await Promise.race([
        fetch(url, {
          ...fetchOptions,
          headers,
        }),
        createTimeoutPromise(requestTimeout)
      ]) as Response;

      if (!response.ok) {
        const errorData = await response.text().catch(() => ({}));
        const error = new Error(`HTTP ${response.status}: ${response.statusText}`);
        (error as any).status = response.status;
        (error as any).data = errorData;
        throw error;
      }

      // Handle different response types
      const contentType = response.headers.get('content-type');
      if (contentType?.includes('application/json')) {
        return response.json();
      } else {
        return response.text() as any;
      }
    };

    return retryRequest(requestFn, requestRetries, retryDelay);
  };

  // HTTP methods
  const get = useCallback(<T = any>(endpoint: string, options?: RequestOptions): Promise<T> => {
    return makeRequest<T>(endpoint, { ...options, method: 'GET' });
  }, [makeRequest]);

  const post = useCallback(<T = any>(
    endpoint: string,
    data?: any,
    options?: RequestOptions
  ): Promise<T> => {
    return makeRequest<T>(endpoint, {
      ...options,
      method: 'POST',
      body: data ? JSON.stringify(data) : undefined,
    });
  }, [makeRequest]);

  const put = useCallback(<T = any>(
    endpoint: string,
    data?: any,
    options?: RequestOptions
  ): Promise<T> => {
    return makeRequest<T>(endpoint, {
      ...options,
      method: 'PUT',
      body: data ? JSON.stringify(data) : undefined,
    });
  }, [makeRequest]);

  const patch = useCallback(<T = any>(
    endpoint: string,
    data?: any,
    options?: RequestOptions
  ): Promise<T> => {
    return makeRequest<T>(endpoint, {
      ...options,
      method: 'PATCH',
      body: data ? JSON.stringify(data) : undefined,
    });
  }, [makeRequest]);

  const deleteRequest = useCallback(<T = any>(
    endpoint: string,
    options?: RequestOptions
  ): Promise<T> => {
    return makeRequest<T>(endpoint, { ...options, method: 'DELETE' });
  }, [makeRequest]);

  // File upload
  const upload = useCallback(<T = any>(
    endpoint: string,
    file: File,
    options?: RequestOptions
  ): Promise<T> => {
    const formData = new FormData();
    formData.append('file', file);

    return makeRequest<T>(endpoint, {
      ...options,
      method: 'POST',
      body: formData,
      headers: {
        ...buildHeaders(options?.headers),
        'Content-Type': 'multipart/form-data', // This will be ignored by fetch
      },
    });
  }, [makeRequest]);

  // File download
  const download = useCallback(async (
    endpoint: string,
    filename: string,
    options?: RequestOptions
  ): Promise<void> => {
    const response = await makeRequest<Blob>(endpoint, {
      ...options,
      method: 'GET',
    });

    const url = URL.createObjectURL(response);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  }, [makeRequest]);

  // Authentication
  const setAuthToken = useCallback((token: string | null) => {
    authTokenRef.current = token;
  }, []);

  // Base URL
  const setBaseURL = useCallback((url: string) => {
    baseURLRef.current = url;
  }, []);

  // Online check
  const isOnline = useCallback((): boolean => {
    return navigator.onLine;
  }, []);

  return {
    get,
    post,
    put,
    patch,
    delete: deleteRequest,
    upload,
    download,
    setAuthToken,
    setBaseURL,
    isOnline,
  };
};
