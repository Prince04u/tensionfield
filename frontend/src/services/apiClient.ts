/**
 * TensionField API Client
 *
 * Comprehensive API client for communicating with the TensionField backend.
 * Handles all HTTP requests, error handling, and response processing.
 */

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000';

export interface ApiResponse<T = any> {
  data?: T;
  error?: string;
  status: number;
  success: boolean;
}

export interface TFLCompileRequest {
  tfl_code: string;
  optimize?: boolean;
}

export interface TFLCompileResponse {
  success: boolean;
  scenario_id?: string;
  compiled_scenario?: any;
  errors?: string[];
  warnings?: string[];
  metadata?: any;
}

export interface ScenarioCreateRequest {
  name: string;
  description?: string;
  actor: any;
  roles: any[];
  obligations: any[];
  contexts?: any[];
  max_steps: number;
  dt?: number;
  termination_conditions?: any[];
  created_by?: string;
}

export interface ScenarioRunRequest {
  async_execution?: boolean;
  parameters?: any;
}

class ApiClient {
  private baseUrl: string;
  private defaultHeaders: Record<string, string>;

  constructor(baseUrl: string = API_BASE_URL) {
    this.baseUrl = baseUrl;
    this.defaultHeaders = {
      'Content-Type': 'application/json',
    };
  }

  // Generic HTTP methods
  private async request<T>(
    method: string,
    endpoint: string,
    data?: any,
    headers?: Record<string, string>
  ): Promise<ApiResponse<T>> {
    try {
      const url = `${this.baseUrl}${endpoint}`;
      const requestHeaders = { ...this.defaultHeaders, ...headers };

      const config: RequestInit = {
        method,
        headers: requestHeaders,
      };

      if (data && (method === 'POST' || method === 'PUT' || method === 'PATCH')) {
        config.body = JSON.stringify(data);
      }

      const response = await fetch(url, config);
      const responseData = await response.json().catch(() => null);

      return {
        data: responseData,
        status: response.status,
        success: response.ok,
        error: response.ok ? undefined : responseData?.error || `HTTP ${response.status}`
      };
    } catch (error: any) {
      console.error(`API ${method} ${endpoint} failed:`, error);
      return {
        error: error.message || 'Network error',
        status: 0,
        success: false
      };
    }
  }

  // TFL DSL Endpoints
  async compileTFL(request: TFLCompileRequest): Promise<ApiResponse<TFLCompileResponse>> {
    return this.request<TFLCompileResponse>('POST', '/tfl/compile', request);
  }

  async validateTFL(tflCode: string): Promise<ApiResponse<any>> {
    return this.request('POST', '/tfl/validate', { tfl_code: tflCode });
  }

  async optimizeTFL(tflCode: string): Promise<ApiResponse<any>> {
    return this.request('POST', '/tfl/optimize', { tfl_code: tflCode });
  }

  async analyzeTFL(tflCode: string): Promise<ApiResponse<any>> {
    return this.request('POST', '/tfl/analyze', { tfl_code: tflCode });
  }

  // Scenario Management Endpoints
  async createScenario(scenario: ScenarioCreateRequest): Promise<ApiResponse<any>> {
    return this.request('POST', '/scenarios', scenario);
  }

  async runScenario(scenarioId: number, runRequest: ScenarioRunRequest): Promise<ApiResponse<any>> {
    return this.request('POST', `/scenarios/${scenarioId}/run`, runRequest);
  }

  async getScenarioState(simulationId: string, step?: number): Promise<ApiResponse<any>> {
    const params = step !== undefined ? `?step=${step}` : '';
    return this.request('GET', `/simulations/${simulationId}/state${params}`);
  }

  async getScenarioAnalytics(simulationId: string, analyticsType: string = 'comprehensive'): Promise<ApiResponse<any>> {
    return this.request('GET', `/scenarios/${simulationId}/analytics?type=${analyticsType}`);
  }

  // Actor Management Endpoints
  async getActors(): Promise<ApiResponse<any>> {
    return this.request('GET', '/actors');
  }

  async getActor(actorId: number): Promise<ApiResponse<any>> {
    return this.request('GET', `/actors/${actorId}`);
  }

  async createActor(actorData: any): Promise<ApiResponse<any>> {
    return this.request('POST', '/actors', actorData);
  }

  async updateActor(actorId: number, updateData: any): Promise<ApiResponse<any>> {
    return this.request('PUT', `/actors/${actorId}`, updateData);
  }

  async deleteActor(actorId: number): Promise<ApiResponse<any>> {
    return this.request('DELETE', `/actors/${actorId}`);
  }

  async getActorAnalytics(actorId: number, analyticsType: string = 'performance_summary'): Promise<ApiResponse<any>> {
    return this.request('GET', `/actors/${actorId}/analytics?type=${analyticsType}`);
  }

  // Role Management Endpoints
  async getRoles(): Promise<ApiResponse<any>> {
    return this.request('GET', '/roles');
  }

  async getRole(roleId: number): Promise<ApiResponse<any>> {
    return this.request('GET', `/roles/${roleId}`);
  }

  async createRole(roleData: any): Promise<ApiResponse<any>> {
    return this.request('POST', '/roles', roleData);
  }

  async updateRole(roleId: number, updateData: any): Promise<ApiResponse<any>> {
    return this.request('PUT', `/roles/${roleId}`, updateData);
  }

  async updateRolePriority(roleId: number, newPriority: number): Promise<ApiResponse<any>> {
    return this.request('PUT', `/roles/${roleId}/priority`, { priority: newPriority });
  }

  async getRoleAnalytics(roleId: number, analyticsType: string = 'performance_summary'): Promise<ApiResponse<any>> {
    return this.request('GET', `/roles/${roleId}/analytics?type=${analyticsType}`);
  }

  // Context Management Endpoints
  async getContexts(): Promise<ApiResponse<any>> {
    return this.request('GET', '/contexts');
  }

  async getContext(contextId: number): Promise<ApiResponse<any>> {
    return this.request('GET', `/contexts/${contextId}`);
  }

  async createContext(contextData: any): Promise<ApiResponse<any>> {
    return this.request('POST', '/contexts', contextData);
  }

  async updateContext(contextId: number, updateData: any): Promise<ApiResponse<any>> {
    return this.request('PUT', `/contexts/${contextId}`, updateData);
  }

  async activateContext(contextId: number, activationParams?: any): Promise<ApiResponse<any>> {
    return this.request('POST', `/contexts/${contextId}/activate`, activationParams || {});
  }

  async deactivateContext(contextId: number, deactivationParams?: any): Promise<ApiResponse<any>> {
    return this.request('POST', `/contexts/${contextId}/deactivate`, deactivationParams || {});
  }

  async getContextAnalytics(contextId: number, analyticsType: string = 'pressure_analysis'): Promise<ApiResponse<any>> {
    return this.request('GET', `/contexts/${contextId}/analytics?type=${analyticsType}`);
  }

  // Advanced Analytics Endpoints
  async getSystemAnalytics(simulationId: string, scope: string = 'comprehensive'): Promise<ApiResponse<any>> {
    return this.request('GET', `/analytics/system/${simulationId}?scope=${scope}`);
  }

  async detectAnomalies(simulationId: string, detectionConfig: any): Promise<ApiResponse<any>> {
    return this.request('POST', `/analytics/anomalies/${simulationId}`, detectionConfig);
  }

  async generateBenchmark(simulationIds: number[], benchmarkConfig: any): Promise<ApiResponse<any>> {
    return this.request('POST', '/analytics/benchmark', { simulation_ids: simulationIds, ...benchmarkConfig });
  }

  async forecastBehavior(simulationId: string, forecastConfig: any): Promise<ApiResponse<any>> {
    return this.request('POST', `/analytics/forecast/${simulationId}`, forecastConfig);
  }

  async getVisualizationData(simulationId: string, visualizationType: string = 'comprehensive'): Promise<ApiResponse<any>> {
    return this.request('GET', `/analytics/visualization/${simulationId}?type=${visualizationType}`);
  }

  // Simulation Control Endpoints
  async pauseSimulation(simulationId: string): Promise<ApiResponse<any>> {
    return this.request('POST', `/simulations/${simulationId}/pause`);
  }

  async resumeSimulation(simulationId: string): Promise<ApiResponse<any>> {
    return this.request('POST', `/simulations/${simulationId}/resume`);
  }

  async stopSimulation(simulationId: string, reason: string = 'user_request'): Promise<ApiResponse<any>> {
    return this.request('POST', `/simulations/${simulationId}/stop`, { reason });
  }

  async getSimulationPerformance(simulationId: string): Promise<ApiResponse<any>> {
    return this.request('GET', `/simulations/${simulationId}/performance`);
  }

  async optimizeSimulation(simulationId: string, optimizationTargets: string[]): Promise<ApiResponse<any>> {
    return this.request('POST', `/simulations/${simulationId}/optimize`, { targets: optimizationTargets });
  }

  async getSimulationHistory(simulationId: string, filters?: any, limit?: number): Promise<ApiResponse<any>> {
    const params = new URLSearchParams();
    if (filters) params.append('filters', JSON.stringify(filters));
    if (limit) params.append('limit', limit.toString());

    const queryString = params.toString();
    return this.request('GET', `/simulations/${simulationId}/history${queryString ? '?' + queryString : ''}`);
  }

  async createSimulationSnapshot(simulationId: string, snapshotType: string = 'full', metadata?: any): Promise<ApiResponse<any>> {
    return this.request('POST', `/simulations/${simulationId}/snapshot`, {
      snapshot_type: snapshotType,
      metadata: metadata || {}
    });
  }

  async restoreSimulationSnapshot(snapshotId: string): Promise<ApiResponse<any>> {
    return this.request('POST', `/simulations/snapshot/${snapshotId}/restore`);
  }

  async getSimulationSnapshots(simulationId: string, filters?: any): Promise<ApiResponse<any>> {
    const params = filters ? `?filters=${JSON.stringify(filters)}` : '';
    return this.request('GET', `/simulations/${simulationId}/snapshots${params}`);
  }

  async executeParameterSweep(baseConfig: any, parameterSpace: any): Promise<ApiResponse<any>> {
    return this.request('POST', '/simulations/sweep', { base_config: baseConfig, parameter_space: parameterSpace });
  }

  async compareSimulations(simulationIds: string[], comparisonCriteria?: string[]): Promise<ApiResponse<any>> {
    return this.request('POST', '/simulations/compare', {
      simulation_ids: simulationIds,
      comparison_criteria: comparisonCriteria || ['tension_levels', 'obligation_success', 'actor_coherence']
    });
  }

  async replaySimulation(simulationId: string, startStep?: number, endStep?: number, stepInterval?: number): Promise<ApiResponse<any>> {
    const params: any = {};
    if (startStep !== undefined) params.start_step = startStep;
    if (endStep !== undefined) params.end_step = endStep;
    if (stepInterval !== undefined) params.step_interval = stepInterval;

    return this.request('POST', `/simulations/${simulationId}/replay`, params);
  }

  // System Management Endpoints
  async getHealth(): Promise<ApiResponse<any>> {
    return this.request('GET', '/health');
  }

  async getSystemMetrics(): Promise<ApiResponse<any>> {
    return this.request('GET', '/system/metrics');
  }

  async resetSystemMetrics(): Promise<ApiResponse<any>> {
    return this.request('POST', '/system/reset-metrics');
  }

  async getSystemStatus(): Promise<ApiResponse<any>> {
    return this.request('GET', '/system/status');
  }

  // Utility methods
  setBaseUrl(url: string): void {
    this.baseUrl = url;
  }

  setAuthToken(token: string): void {
    this.defaultHeaders['Authorization'] = `Bearer ${token}`;
  }

  clearAuthToken(): void {
    delete this.defaultHeaders['Authorization'];
  }

  // Batch operations
  async batchRequests(requests: Array<{ method: string; endpoint: string; data?: any }>): Promise<ApiResponse<any>[]> {
    const promises = requests.map(req =>
      this.request(req.method, req.endpoint, req.data)
    );

    try {
      return await Promise.all(promises);
    } catch (error: any) {
      console.error('Batch request failed:', error);
      throw error;
    }
  }

  // Streaming data (for large datasets)
  async getStreamingData(endpoint: string, onChunk: (chunk: any) => void): Promise<void> {
    try {
      const url = `${this.baseUrl}${endpoint}`;
      const response = await fetch(url, {
        method: 'GET',
        headers: this.defaultHeaders,
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }

      const reader = response.body?.getReader();
      const decoder = new TextDecoder();

      if (!reader) {
        throw new Error('Response body not available');
      }

      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();

        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');

        // Process complete lines
        for (let i = 0; i < lines.length - 1; i++) {
          const line = lines[i].trim();
          if (line) {
            try {
              const chunk = JSON.parse(line);
              onChunk(chunk);
            } catch (e) {
              // Skip malformed chunks
              console.warn('Skipping malformed chunk:', line);
            }
          }
        }

        buffer = lines[lines.length - 1];
      }

    } catch (error: any) {
      console.error(`Streaming request to ${endpoint} failed:`, error);
      throw error;
    }
  }
}

// Export singleton instance
export const apiClient = new ApiClient();

// Export types and classes
export default ApiClient;
