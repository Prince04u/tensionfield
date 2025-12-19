import { useState, useEffect, useCallback } from 'react';

interface UseLocalStorageOptions<T> {
  defaultValue?: T;
  serialize?: (value: T) => string;
  deserialize?: (value: string) => T;
  enableCaching?: boolean;
  cacheTimeout?: number;
}

interface UseLocalStorageReturn<T> {
  value: T;
  setValue: (value: T | ((prevValue: T) => T)) => void;
  removeValue: () => void;
  hasValue: boolean;
  isExpired: boolean;
  refreshCache: () => void;
  clearCache: () => void;
}

// Default serializers
const defaultSerialize = <T>(value: T): string => JSON.stringify(value);
const defaultDeserialize = <T>(value: string): T => JSON.parse(value);

// Cache entry structure
interface CacheEntry<T> {
  data: T;
  timestamp: number;
  expiresAt?: number;
}

export const useLocalStorage = <T>(
  key: string,
  options: UseLocalStorageOptions<T> = {}
): UseLocalStorageReturn<T> => {
  const {
    defaultValue,
    serialize = defaultSerialize,
    deserialize = defaultDeserialize,
    enableCaching = true,
    cacheTimeout = 5 * 60 * 1000, // 5 minutes
  } = options;

  // State
  const [value, setValueState] = useState<T>(() => {
    try {
      const item = localStorage.getItem(key);
      if (item) {
        if (enableCaching) {
          const cacheEntry: CacheEntry<T> = JSON.parse(item);
          if (cacheEntry.expiresAt && Date.now() > cacheEntry.expiresAt) {
            // Cache expired, remove it
            localStorage.removeItem(key);
            return defaultValue as T;
          }
          return cacheEntry.data;
        } else {
          return deserialize(item);
        }
      }
      return defaultValue as T;
    } catch (error) {
      console.warn(`Error reading localStorage key "${key}":`, error);
      return defaultValue as T;
    }
  });

  const [isExpired, setIsExpired] = useState<boolean>(false);

  // Check if value exists
  const hasValue = value !== undefined && value !== null;

  // Set value
  const setValue = useCallback((newValue: T | ((prevValue: T) => T)) => {
    try {
      const valueToStore = typeof newValue === 'function'
        ? (newValue as (prevValue: T) => T)(value)
        : newValue;

      setValueState(valueToStore);

      if (enableCaching) {
        const cacheEntry: CacheEntry<T> = {
          data: valueToStore,
          timestamp: Date.now(),
          expiresAt: Date.now() + cacheTimeout,
        };
        localStorage.setItem(key, JSON.stringify(cacheEntry));
      } else {
        localStorage.setItem(key, serialize(valueToStore));
      }

      setIsExpired(false);
    } catch (error) {
      console.warn(`Error setting localStorage key "${key}":`, error);
    }
  }, [key, value, serialize, enableCaching, cacheTimeout]);

  // Remove value
  const removeValue = useCallback(() => {
    try {
      localStorage.removeItem(key);
      setValueState(defaultValue as T);
      setIsExpired(false);
    } catch (error) {
      console.warn(`Error removing localStorage key "${key}":`, error);
    }
  }, [key, defaultValue]);

  // Refresh cache
  const refreshCache = useCallback(() => {
    try {
      const item = localStorage.getItem(key);
      if (item && enableCaching) {
        const cacheEntry: CacheEntry<T> = JSON.parse(item);
        cacheEntry.expiresAt = Date.now() + cacheTimeout;
        localStorage.setItem(key, JSON.stringify(cacheEntry));
        setIsExpired(false);
      }
    } catch (error) {
      console.warn(`Error refreshing cache for key "${key}":`, error);
    }
  }, [key, enableCaching, cacheTimeout]);

  // Clear cache
  const clearCache = useCallback(() => {
    removeValue();
  }, [removeValue]);

  // Check cache expiration
  useEffect(() => {
    if (!enableCaching) return;

    const checkExpiration = () => {
      try {
        const item = localStorage.getItem(key);
        if (item) {
          const cacheEntry: CacheEntry<T> = JSON.parse(item);
          if (cacheEntry.expiresAt && Date.now() > cacheEntry.expiresAt) {
            setIsExpired(true);
          } else {
            setIsExpired(false);
          }
        }
      } catch (error) {
        console.warn(`Error checking cache expiration for key "${key}":`, error);
      }
    };

    // Check immediately
    checkExpiration();

    // Set up interval to check periodically
    const interval = setInterval(checkExpiration, 60000); // Check every minute

    return () => clearInterval(interval);
  }, [key, enableCaching]);

  // Listen for storage changes from other tabs/windows
  useEffect(() => {
    const handleStorageChange = (e: StorageEvent) => {
      if (e.key === key && e.newValue !== null) {
        try {
          if (enableCaching) {
            const cacheEntry: CacheEntry<T> = JSON.parse(e.newValue);
            if (cacheEntry.expiresAt && Date.now() > cacheEntry.expiresAt) {
              setIsExpired(true);
              return;
            }
            setValueState(cacheEntry.data);
            setIsExpired(false);
          } else {
            setValueState(deserialize(e.newValue));
          }
        } catch (error) {
          console.warn(`Error handling storage change for key "${key}":`, error);
        }
      } else if (e.key === key && e.newValue === null) {
        // Key was removed
        setValueState(defaultValue as T);
        setIsExpired(false);
      }
    };

    window.addEventListener('storage', handleStorageChange);
    return () => window.removeEventListener('storage', handleStorageChange);
  }, [key, deserialize, defaultValue, enableCaching]);

  return {
    value,
    setValue,
    removeValue,
    hasValue,
    isExpired,
    refreshCache,
    clearCache,
  };
};

// Specialized hooks for common use cases

export const useCachedSimulationData = <T>(key: string, defaultValue?: T) => {
  return useLocalStorage<T>(key, {
    defaultValue,
    enableCaching: true,
    cacheTimeout: 10 * 60 * 1000, // 10 minutes for simulation data
  });
};

export const usePersistentSettings = <T>(key: string, defaultValue?: T) => {
  return useLocalStorage<T>(`settings_${key}`, {
    defaultValue,
    enableCaching: false, // Settings should persist without expiration
  });
};

export const useSessionCache = <T>(key: string, defaultValue?: T) => {
  return useLocalStorage<T>(`session_${key}`, {
    defaultValue,
    enableCaching: true,
    cacheTimeout: 30 * 60 * 1000, // 30 minutes for session data
  });
};

// Utility functions for bulk operations
export const clearAllLocalStorage = (): void => {
  try {
    localStorage.clear();
  } catch (error) {
    console.warn('Error clearing localStorage:', error);
  }
};

export const clearExpiredCache = (): void => {
  try {
    const keys = Object.keys(localStorage);
    keys.forEach(key => {
      try {
        const item = localStorage.getItem(key);
        if (item) {
          const cacheEntry = JSON.parse(item);
          if (cacheEntry.expiresAt && Date.now() > cacheEntry.expiresAt) {
            localStorage.removeItem(key);
          }
        }
      } catch {
        // Ignore parsing errors
      }
    });
  } catch (error) {
    console.warn('Error clearing expired cache:', error);
  }
};

export const getStorageSize = (): { used: number; available: number } => {
  try {
    let used = 0;
    const keys = Object.keys(localStorage);
    keys.forEach(key => {
      const item = localStorage.getItem(key);
      if (item) {
        used += item.length + key.length;
      }
    });

    // Estimate available space (this is approximate)
    const available = 5 * 1024 * 1024; // Assume 5MB available

    return { used, available };
  } catch (error) {
    console.warn('Error calculating storage size:', error);
    return { used: 0, available: 0 };
  }
};
