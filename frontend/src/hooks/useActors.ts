import { useState, useEffect, useCallback } from 'react';
import { apiClient } from '../services/apiClient';

export interface Actor {
  actor_id: number;
  name: string;
  base_capacity: number;
  current_capacity: number;
  resilience: number;
  status: string;
  created_at: string;
  last_updated: string;
  tension_level?: number;
  identity_coherence?: number;
  identity_strain?: number;
}

export interface ActorCreateData {
  name: string;
  base_capacity: number;
  resilience: number;
}

interface UseActorsReturn {
  actors: Actor[];
  loading: boolean;
  error: string | null;
  loadActors: () => Promise<void>;
  getActor: (id: number) => Actor | undefined;
  createActor: (data: ActorCreateData) => Promise<Actor | null>;
  updateActor: (id: number, data: Partial<Actor>) => Promise<boolean>;
  deleteActor: (id: number) => Promise<boolean>;
  getActorAnalytics: (id: number) => Promise<any>;
}

const useActors = (): UseActorsReturn => {
  const [actors, setActors] = useState<Actor[]>([]);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  // Load all actors
  const loadActors = useCallback(async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await apiClient.getActors();

      if (response.success && response.data) {
        setActors(response.data.actors || []);
      } else {
        setError(response.error || 'Failed to load actors');
      }
    } catch (err: any) {
      setError(err.message || 'Failed to load actors');
    } finally {
      setLoading(false);
    }
  }, []);

  // Get a single actor
  const getActor = useCallback((id: number): Actor | undefined => {
    return actors.find(actor => actor.actor_id === id);
  }, [actors]);

  // Create a new actor
  const createActor = useCallback(async (data: ActorCreateData): Promise<Actor | null> => {
    setLoading(true);
    setError(null);

    try {
      const response = await apiClient.createActor(data);

      if (response.success && response.data) {
        const newActor = response.data;
        setActors(prev => [...prev, newActor]);
        return newActor;
      } else {
        setError(response.error || 'Failed to create actor');
        return null;
      }
    } catch (err: any) {
      setError(err.message || 'Failed to create actor');
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  // Update an existing actor
  const updateActor = useCallback(async (id: number, data: Partial<Actor>): Promise<boolean> => {
    setLoading(true);
    setError(null);

    try {
      const response = await apiClient.updateActor(id, data);

      if (response.success) {
        // Update local state
        setActors(prev => prev.map(actor =>
          actor.actor_id === id ? { ...actor, ...data } : actor
        ));
        return true;
      } else {
        setError(response.error || 'Failed to update actor');
        return false;
      }
    } catch (err: any) {
      setError(err.message || 'Failed to update actor');
      return false;
    } finally {
      setLoading(false);
    }
  }, []);

  // Delete an actor
  const deleteActor = useCallback(async (id: number): Promise<boolean> => {
    setLoading(true);
    setError(null);

    try {
      const response = await apiClient.deleteActor(id);

      if (response.success) {
        // Remove from local state
        setActors(prev => prev.filter(actor => actor.actor_id !== id));
        return true;
      } else {
        setError(response.error || 'Failed to delete actor');
        return false;
      }
    } catch (err: any) {
      setError(err.message || 'Failed to delete actor');
      return false;
    } finally {
      setLoading(false);
    }
  }, []);

  // Get analytics for an actor
  const getActorAnalytics = useCallback(async (id: number): Promise<any> => {
    try {
      const response = await apiClient.getActorAnalytics(id);

      if (response.success) {
        return response.data;
      } else {
        setError(response.error || 'Failed to get actor analytics');
        return null;
      }
    } catch (err: any) {
      setError(err.message || 'Failed to get actor analytics');
      return null;
    }
  }, []);

  // Auto-load actors on mount
  useEffect(() => {
    loadActors();
  }, [loadActors]);

  return {
    actors,
    loading,
    error,
    loadActors,
    getActor,
    createActor,
    updateActor,
    deleteActor,
    getActorAnalytics
  };
};

export default useActors;
