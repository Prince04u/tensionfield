import React, { useState, useCallback } from 'react';
import './ControlPanel.css';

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

interface Scenario {
  scenario_id: string;
  name: string;
  description: string;
  created_at: string;
  status: string;
}

interface ControlPanelProps {
  simulationState: SimulationState | null;
  scenarios: Scenario[];
  onStartSimulation: (scenarioId: string) => void;
  onPauseSimulation: () => void;
  onResumeSimulation: () => void;
  onStopSimulation: () => void;
  onResetSimulation: () => void;
  onStepSimulation: () => void;
  onLoadScenario: (scenarioId: string) => void;
  onCreateScenario: (name: string, description: string) => void;
  onExportData: (format: 'json' | 'csv' | 'pdf') => void;
  onImportData: (data: any) => void;
  isLoading: boolean;
}

const ControlPanel: React.FC<ControlPanelProps> = ({
  simulationState,
  scenarios,
  onStartSimulation,
  onPauseSimulation,
  onResumeSimulation,
  onStopSimulation,
  onResetSimulation,
  onStepSimulation,
  onLoadScenario,
  onCreateScenario,
  onExportData,
  onImportData,
  isLoading
}) => {
  const [selectedScenario, setSelectedScenario] = useState<string>('');
  const [newScenarioName, setNewScenarioName] = useState<string>('');
  const [newScenarioDescription, setNewScenarioDescription] = useState<string>('');
  const [showCreateScenario, setShowCreateScenario] = useState<boolean>(false);
  const [showExportOptions, setShowExportOptions] = useState<boolean>(false);
  const [simulationSpeed, setSimulationSpeed] = useState<number>(1);
  const [autoRun, setAutoRun] = useState<boolean>(false);

  // Handle simulation controls
  const handleStart = useCallback(() => {
    if (selectedScenario) {
      onStartSimulation(selectedScenario);
    }
  }, [selectedScenario, onStartSimulation]);

  const handleStep = useCallback(() => {
    onStepSimulation();
  }, [onStepSimulation]);

  const handlePause = useCallback(() => {
    onPauseSimulation();
  }, [onPauseSimulation]);

  const handleResume = useCallback(() => {
    onResumeSimulation();
  }, [onResumeSimulation]);

  const handleStop = useCallback(() => {
    onStopSimulation();
  }, [onStopSimulation]);

  const handleReset = useCallback(() => {
    onResetSimulation();
  }, [onResetSimulation]);

  // Handle scenario management
  const handleCreateScenario = useCallback(() => {
    if (newScenarioName.trim()) {
      onCreateScenario(newScenarioName, newScenarioDescription);
      setNewScenarioName('');
      setNewScenarioDescription('');
      setShowCreateScenario(false);
    }
  }, [newScenarioName, newScenarioDescription, onCreateScenario]);

  const handleLoadScenario = useCallback(() => {
    if (selectedScenario) {
      onLoadScenario(selectedScenario);
    }
  }, [selectedScenario, onLoadScenario]);

  // Handle data export/import
  const handleExport = useCallback((format: 'json' | 'csv' | 'pdf') => {
    onExportData(format);
    setShowExportOptions(false);
  }, [onExportData]);

  const handleImport = useCallback((event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      const reader = new FileReader();
      reader.onload = (e) => {
        try {
          const data = JSON.parse(e.target?.result as string);
          onImportData(data);
        } catch (error) {
          console.error('Invalid file format:', error);
          // TODO: Show error notification
        }
      };
      reader.readAsText(file);
    }
  }, [onImportData]);

  // Get status color
  const getStatusColor = (status: string): string => {
    switch (status.toLowerCase()) {
      case 'running': return '#28a745';
      case 'paused': return '#ffc107';
      case 'stopped': return '#dc3545';
      case 'completed': return '#17a2b8';
      default: return '#6c757d';
    }
  };

  // Get status text
  const getStatusText = (status: string): string => {
    switch (status.toLowerCase()) {
      case 'running': return 'Running';
      case 'paused': return 'Paused';
      case 'stopped': return 'Stopped';
      case 'completed': return 'Completed';
      case 'idle': return 'Ready';
      default: return 'Unknown';
    }
  };

  return (
    <div className="control-panel">
      {/* Simulation Status */}
      <div className="panel-section">
        <h3>Simulation Status</h3>
        <div className="status-display">
          <div className="status-indicator">
            <span
              className="status-dot"
              style={{ backgroundColor: getStatusColor(simulationState?.status || 'idle') }}
            ></span>
            <span className="status-text">
              {getStatusText(simulationState?.status || 'idle')}
            </span>
          </div>
          {simulationState && (
            <div className="status-details">
              <div className="detail-item">
                <label>Step:</label>
                <span>{simulationState.current_step}</span>
              </div>
              <div className="detail-item">
                <label>Tension:</label>
                <span>{simulationState.total_tension.toFixed(2)}</span>
              </div>
              <div className="detail-item">
                <label>Simulation ID:</label>
                <span className="simulation-id">{simulationState.simulation_id}</span>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Simulation Controls */}
      <div className="panel-section">
        <h3>Simulation Controls</h3>
        <div className="control-buttons">
          <button
            className="control-btn primary"
            onClick={handleStart}
            disabled={!selectedScenario || isLoading || simulationState?.status === 'running'}
          >
            ▶️ Start
          </button>

          <button
            className="control-btn"
            onClick={handleStep}
            disabled={isLoading || simulationState?.status === 'running'}
          >
            ⏯️ Step
          </button>

          <button
            className="control-btn"
            onClick={handlePause}
            disabled={isLoading || simulationState?.status !== 'running'}
          >
            ⏸️ Pause
          </button>

          <button
            className="control-btn"
            onClick={handleResume}
            disabled={isLoading || simulationState?.status !== 'paused'}
          >
            ▶️ Resume
          </button>

          <button
            className="control-btn danger"
            onClick={handleStop}
            disabled={isLoading || !simulationState || simulationState.status === 'stopped'}
          >
            ⏹️ Stop
          </button>

          <button
            className="control-btn warning"
            onClick={handleReset}
            disabled={isLoading}
          >
            🔄 Reset
          </button>
        </div>

        {/* Speed Control */}
        <div className="speed-control">
          <label>Speed: {simulationSpeed}x</label>
          <input
            type="range"
            min="0.1"
            max="5"
            step="0.1"
            value={simulationSpeed}
            onChange={(e) => setSimulationSpeed(parseFloat(e.target.value))}
          />
          <div className="speed-labels">
            <span>0.1x</span>
            <span>5x</span>
          </div>
        </div>

        {/* Auto-run toggle */}
        <div className="auto-run-control">
          <label className="checkbox-label">
            <input
              type="checkbox"
              checked={autoRun}
              onChange={(e) => setAutoRun(e.target.checked)}
            />
            Auto-run simulation
          </label>
        </div>
      </div>

      {/* Scenario Management */}
      <div className="panel-section">
        <h3>Scenario Management</h3>

        {/* Scenario Selection */}
        <div className="scenario-selector">
          <label>Select Scenario:</label>
          <select
            value={selectedScenario}
            onChange={(e) => setSelectedScenario(e.target.value)}
          >
            <option value="">-- Choose Scenario --</option>
            {scenarios.map(scenario => (
              <option key={scenario.scenario_id} value={scenario.scenario_id}>
                {scenario.name}
              </option>
            ))}
          </select>
          <button
            className="load-btn"
            onClick={handleLoadScenario}
            disabled={!selectedScenario}
          >
            📂 Load
          </button>
        </div>

        {/* Create New Scenario */}
        <div className="create-scenario">
          <button
            className="create-btn"
            onClick={() => setShowCreateScenario(!showCreateScenario)}
          >
            ➕ Create New Scenario
          </button>

          {showCreateScenario && (
            <div className="create-form">
              <input
                type="text"
                placeholder="Scenario Name"
                value={newScenarioName}
                onChange={(e) => setNewScenarioName(e.target.value)}
              />
              <textarea
                placeholder="Description (optional)"
                value={newScenarioDescription}
                onChange={(e) => setNewScenarioDescription(e.target.value)}
                rows={3}
              />
              <div className="form-actions">
                <button
                  className="save-btn"
                  onClick={handleCreateScenario}
                  disabled={!newScenarioName.trim()}
                >
                  💾 Save
                </button>
                <button
                  className="cancel-btn"
                  onClick={() => setShowCreateScenario(false)}
                >
                  ❌ Cancel
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Scenario List */}
        <div className="scenario-list">
          <h4>Available Scenarios</h4>
          <div className="scenarios">
            {scenarios.map(scenario => (
              <div
                key={scenario.scenario_id}
                className={`scenario-item ${selectedScenario === scenario.scenario_id ? 'selected' : ''}`}
                onClick={() => setSelectedScenario(scenario.scenario_id)}
              >
                <div className="scenario-header">
                  <span className="scenario-name">{scenario.name}</span>
                  <span className={`scenario-status status-${scenario.status.toLowerCase()}`}>
                    {scenario.status}
                  </span>
                </div>
                <div className="scenario-meta">
                  <span className="scenario-date">
                    {new Date(scenario.created_at).toLocaleDateString()}
                  </span>
                </div>
                {scenario.description && (
                  <div className="scenario-description">
                    {scenario.description}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Data Management */}
      <div className="panel-section">
        <h3>Data Management</h3>

        {/* Export Options */}
        <div className="export-section">
          <button
            className="export-btn"
            onClick={() => setShowExportOptions(!showExportOptions)}
          >
            📤 Export Data
          </button>

          {showExportOptions && (
            <div className="export-options">
              <button onClick={() => handleExport('json')}>
                📄 JSON
              </button>
              <button onClick={() => handleExport('csv')}>
                📊 CSV
              </button>
              <button onClick={() => handleExport('pdf')}>
                📕 PDF Report
              </button>
            </div>
          )}
        </div>

        {/* Import */}
        <div className="import-section">
          <label className="file-label">
            📥 Import Data
            <input
              type="file"
              accept=".json"
              onChange={handleImport}
              style={{ display: 'none' }}
            />
          </label>
        </div>

        {/* Quick Actions */}
        <div className="quick-actions">
          <button
            className="quick-btn"
            onClick={() => onExportData('json')}
            disabled={!simulationState}
          >
            💾 Save Snapshot
          </button>
          <button
            className="quick-btn"
            onClick={() => window.location.reload()}
          >
            🔄 Refresh
          </button>
        </div>
      </div>

      {/* Loading Indicator */}
      {isLoading && (
        <div className="loading-overlay">
          <div className="loading-spinner"></div>
          <span>Processing...</span>
        </div>
      )}
    </div>
  );
};

export default ControlPanel;
