import { useState, useEffect, useCallback, useRef } from 'react';

interface SimulationState {
  simulation_id: string;
  current_step: number;
  total_tension: number;
  status: string;
  actor_state?: any;
  role_states?: Record<string, any>;
  obligation_states?: Record<string, any>;
  active_conflicts?: any[];
}

interface AnalyticsData {
  simulation_id: string;
  analytics_type: string;
  results: any;
}

interface Scenario {
  scenario_id: string;
  name: string;
  description: string;
  created_at: string;
  status: string;
}

interface UseSimulationOptions {
  autoRefresh?: boolean;
  refreshInterval?: number;
  onError?: (error: Error) => void;
}

interface UseSimulationReturn {
  // State
  simulationState: SimulationState | null;
  analyticsData: AnalyticsData | null;
  scenarios: Scenario[];
  isLoading: boolean;
  error: Error | null;

  // Actions
  startSimulation: (scenarioId: string) => Promise<void>;
  pauseSimulation: () => Promise<void>;
  resumeSimulation: () => Promise<void>;
  stopSimulation: () => Promise<void>;
  resetSimulation: () => Promise<void>;
  stepSimulation: () => Promise<void>;
  loadScenario: (scenarioId: string) => Promise<void>;
  createScenario: (name: string, description: string) => Promise<void>;
  exportData: (format: 'json' | 'csv' | 'pdf') => Promise<void>;
  importData: (data: any) => Promise<void>;
  getAnalytics: (type: string) => Promise<void>;

  // Utilities
  refreshData: () => Promise<void>;
  clearError: () => void;
}

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

export const useSimulation = (options: UseSimulationOptions = {}): UseSimulationReturn => {
  const {
    autoRefresh = false,
    refreshInterval = 2000,
    onError
  } = options;

  // State
  const [simulationState, setSimulationState] = useState<SimulationState | null>(null);
  const [analyticsData, setAnalyticsData] = useState<AnalyticsData | null>(null);
  const [scenarios, setScenarios] = useState<Scenario[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [error, setError] = useState<Error | null>(null);

  // Refs
  const intervalRef = useRef<NodeJS.Timeout | null>(null);
  const abortControllerRef = useRef<AbortController | null>(null);

  // Error handling
  const handleError = useCallback((error: Error) => {
    setError(error);
    setIsLoading(false);
    onError?.(error);
  }, [onError]);

  // API calls
  const apiCall = useCallback(async (endpoint: string, options: RequestInit = {}) => {
    try {
      // Cancel previous request if still pending
      if (abortControllerRef.current) {
        abortControllerRef.current.abort();
      }

      abortControllerRef.current = new AbortController();

      const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        ...options,
        signal: abortControllerRef.current.signal,
        headers: {
          'Content-Type': 'application/json',
          ...options.headers,
        },
      });

      if (!response.ok) {
        throw new Error(`API call failed: ${response.status} ${response.statusText}`);
      }

      const data = await response.json();
      return data;
    } catch (error) {
      if (error instanceof Error && error.name === 'AbortError') {
        // Request was cancelled, ignore
        return null;
      }
      throw error;
    }
  }, []);

  // Data fetching
  const fetchSimulationState = useCallback(async () => {
    try {
      const data = await apiCall('/api/simulation/state');
      if (data) {
        setSimulationState(data);
        setError(null);
      }
    } catch (error) {
      handleError(error as Error);
    }
  }, [apiCall, handleError]);

  const fetchScenarios = useCallback(async () => {
    try {
      const data = await apiCall('/api/scenarios');
      if (data) {
        setScenarios(data);
      }
    } catch (error) {
      handleError(error as Error);
    }
  }, [apiCall, handleError]);

  const fetchAnalytics = useCallback(async (type: string) => {
    try {
      setIsLoading(true);
      const data = await apiCall(`/api/analytics/${type}`);
      if (data) {
        setAnalyticsData(data);
      }
    } catch (error) {
      handleError(error as Error);
    } finally {
      setIsLoading(false);
    }
  }, [apiCall, handleError]);

  // Simulation actions
  const startSimulation = useCallback(async (scenarioId: string) => {
    try {
      setIsLoading(true);
      await apiCall('/api/simulation/start', {
        method: 'POST',
        body: JSON.stringify({ scenario_id: scenarioId }),
      });
      await fetchSimulationState();
    } catch (error) {
      handleError(error as Error);
    } finally {
      setIsLoading(false);
    }
  }, [apiCall, fetchSimulationState, handleError]);

  const pauseSimulation = useCallback(async () => {
    try {
      setIsLoading(true);
      await apiCall('/api/simulation/pause', { method: 'POST' });
      await fetchSimulationState();
    } catch (error) {
      handleError(error as Error);
    } finally {
      setIsLoading(false);
    }
  }, [apiCall, fetchSimulationState, handleError]);

  const resumeSimulation = useCallback(async () => {
    try {
      setIsLoading(true);
      await apiCall('/api/simulation/resume', { method: 'POST' });
      await fetchSimulationState();
    } catch (error) {
      handleError(error as Error);
    } finally {
      setIsLoading(false);
    }
  }, [apiCall, fetchSimulationState, handleError]);

  const stopSimulation = useCallback(async () => {
    try {
      setIsLoading(true);
      await apiCall('/api/simulation/stop', { method: 'POST' });
      await fetchSimulationState();
    } catch (error) {
      handleError(error as Error);
    } finally {
      setIsLoading(false);
    }
  }, [apiCall, fetchSimulationState, handleError]);

  const resetSimulation = useCallback(async () => {
    try {
      setIsLoading(true);
      await apiCall('/api/simulation/reset', { method: 'POST' });
      await fetchSimulationState();
    } catch (error) {
      handleError(error as Error);
    } finally {
      setIsLoading(false);
    }
  }, [apiCall, fetchSimulationState, handleError]);

  const stepSimulation = useCallback(async () => {
    try {
      setIsLoading(true);
      await apiCall('/api/simulation/step', { method: 'POST' });
      await fetchSimulationState();
    } catch (error) {
      handleError(error as Error);
    } finally {
      setIsLoading(false);
    }
  }, [apiCall, fetchSimulationState, handleError]);

  const loadScenario = useCallback(async (scenarioId: string) => {
    try {
      setIsLoading(true);
      await apiCall(`/api/scenarios/${scenarioId}/load`, { method: 'POST' });
      await fetchSimulationState();
    } catch (error) {
      handleError(error as Error);
    } finally {
      setIsLoading(false);
    }
  }, [apiCall, fetchSimulationState, handleError]);

  const createScenario = useCallback(async (name: string, description: string) => {
    try {
      setIsLoading(true);
      await apiCall('/api/scenarios', {
        method: 'POST',
        body: JSON.stringify({
          name,
          description,
          created_at: new Date().toISOString(),
          status: 'draft'
        }),
      });
      await fetchScenarios();
    } catch (error) {
      handleError(error as Error);
    } finally {
      setIsLoading(false);
    }
  }, [apiCall, fetchScenarios, handleError]);

  const exportData = useCallback(async (format: 'json' | 'csv' | 'pdf') => {
    try {
      setIsLoading(true);
      const data = await apiCall(`/api/export/${format}`, { method: 'POST' });

      // Trigger download
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `tensionfield_export_${new Date().toISOString().split('T')[0]}.${format}`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    } catch (error) {
      handleError(error as Error);
    } finally {
      setIsLoading(false);
    }
  }, [apiCall, handleError]);

  const importData = useCallback(async (data: any) => {
    try {
      setIsLoading(true);
      await apiCall('/api/import', {
        method: 'POST',
        body: JSON.stringify(data),
      });
      await fetchSimulationState();
      await fetchScenarios();
    } catch (error) {
      handleError(error as Error);
    } finally {
      setIsLoading(false);
    }
  }, [apiCall, fetchSimulationState, fetchScenarios, handleError]);

  const getAnalytics = useCallback(async (type: string) => {
    await fetchAnalytics(type);
  }, [fetchAnalytics]);

  // Refresh data
  const refreshData = useCallback(async () => {
    await Promise.all([
      fetchSimulationState(),
      fetchScenarios(),
    ]);
  }, [fetchSimulationState, fetchScenarios]);

  // Clear error
  const clearError = useCallback(() => {
    setError(null);
  }, []);

  // Auto-refresh effect
  useEffect(() => {
    if (autoRefresh && simulationState?.status === 'running') {
      intervalRef.current = setInterval(fetchSimulationState, refreshInterval);
    } else {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
        intervalRef.current = null;
      }
    }

    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
      }
    };
  }, [autoRefresh, refreshInterval, simulationState?.status, fetchSimulationState]);

  // Initial data load
  useEffect(() => {
    refreshData();
  }, [refreshData]);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (abortControllerRef.current) {
        abortControllerRef.current.abort();
      }
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
      }
    };
  }, []);

  return {
    // State
    simulationState,
    analyticsData,
    scenarios,
    isLoading,
    error,

    // Actions
    startSimulation,
    pauseSimulation,
    resumeSimulation,
    stopSimulation,
    resetSimulation,
    stepSimulation,
    loadScenario,
    createScenario,
    exportData,
    importData,
    getAnalytics,

    // Utilities
    refreshData,
    clearError,
  };
};
