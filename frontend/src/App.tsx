import React, { useState, useEffect } from 'react';
import './App.css';

// Components
import RoleConflictView from './engine/RoleConflictView';
import TensionHeatmap from './engine/TensionHeatmap';
import ObligationTimeline from './engine/ObligationTimeline';
import IdentityStrainView from './engine/IdentityStrainView';
import RoleCollapseGraph from './engine/RoleCollapseGraph';

// Panels
import ActorPanel from './panels/ActorPanel';
import RolePanel from './panels/RolePanel';
import ContextPanel from './panels/ContextPanel';
import ScenarioPanel from './panels/ScenarioPanel';
import SimulationPanel from './panels/SimulationPanel';
import AnalyticsPanel from './panels/AnalyticsPanel';

// Hooks
import useActors from './hooks/useActors';
import useRoles from './hooks/useRoles';
import useContexts from './hooks/useContexts';
import useSimulation from './hooks/useSimulation';
import useAnalytics from './hooks/useAnalytics';

// Services
import { apiClient } from './services/apiClient';

// Types
interface SimulationState {
  simulation_id: string;
  current_step: number;
  total_tension: number;
  status: string;
  actor_state?: any;
  role_states?: any;
  obligation_states?: any;
  active_conflicts?: any[];
}

interface AnalyticsData {
  simulation_id: string;
  analytics_type: string;
  results: any;
}

const App: React.FC = () => {
  // State management
  const [activeView, setActiveView] = useState<string>('role-conflict');
  const [simulationState, setSimulationState] = useState<SimulationState | null>(null);
  const [analyticsData, setAnalyticsData] = useState<AnalyticsData | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [sidebarCollapsed, setSidebarCollapsed] = useState<boolean>(false);

  // Custom hooks
  const actors = useActors();
  const roles = useRoles();
  const contexts = useContexts();
  const simulation = useSimulation();
  const analytics = useAnalytics();

  // Views configuration
  const views = [
    { id: 'role-conflict', name: 'Role Conflicts', component: RoleConflictView },
    { id: 'tension-heatmap', name: 'Tension Heatmap', component: TensionHeatmap },
    { id: 'obligation-timeline', name: 'Obligation Timeline', component: ObligationTimeline },
    { id: 'identity-strain', name: 'Identity Strain', component: IdentityStrainView },
    { id: 'role-collapse', name: 'Role Collapse', component: RoleCollapseGraph }
  ];

  // Panels configuration
  const panels = [
    { id: 'actors', name: 'Actors', component: ActorPanel },
    { id: 'roles', name: 'Roles', component: RolePanel },
    { id: 'contexts', name: 'Contexts', component: ContextPanel },
    { id: 'scenarios', name: 'Scenarios', component: ScenarioPanel },
    { id: 'simulation', name: 'Simulation', component: SimulationPanel },
    { id: 'analytics', name: 'Analytics', component: AnalyticsPanel }
  ];

  // Initialize application
  useEffect(() => {
    initializeApplication();
  }, []);

  const initializeApplication = async () => {
    try {
      setIsLoading(true);
      setError(null);

      // Load initial data
      await Promise.all([
        actors.loadActors(),
        roles.loadRoles(),
        contexts.loadContexts(),
        simulation.loadScenarios()
      ]);

      // Check system health
      const healthResponse = await apiClient.get('/health');
      if (!healthResponse.status === 'healthy') {
        setError('System health check failed');
      }

    } catch (err: any) {
      setError(`Failed to initialize application: ${err.message}`);
      console.error('Initialization error:', err);
    } finally {
      setIsLoading(false);
    }
  };

  // Handle simulation state updates
  const handleSimulationUpdate = (newState: SimulationState) => {
    setSimulationState(newState);

    // Trigger analytics update if simulation is running
    if (newState.status === 'running' || newState.status === 'completed') {
      updateAnalytics(newState.simulation_id);
    }
  };

  // Update analytics data
  const updateAnalytics = async (simulationId: string) => {
    try {
      const analyticsResponse = await analytics.loadAnalytics(simulationId, 'comprehensive');
      setAnalyticsData(analyticsResponse);
    } catch (err: any) {
      console.error('Failed to load analytics:', err);
    }
  };

  // Get current view component
  const CurrentViewComponent = views.find(view => view.id === activeView)?.component || RoleConflictView;

  // Loading state
  if (isLoading) {
    return (
      <div className="app loading">
        <div className="loading-spinner">
          <div className="spinner"></div>
          <p>Loading TensionField...</p>
        </div>
      </div>
    );
  }

  // Error state
  if (error) {
    return (
      <div className="app error">
        <div className="error-message">
          <h2>❌ Error</h2>
          <p>{error}</p>
          <button onClick={initializeApplication}>Retry</button>
        </div>
      </div>
    );
  }

  return (
    <div className="app">
      {/* Header */}
      <header className="app-header">
        <div className="header-content">
          <h1 className="app-title">
            🎭 TensionField
          </h1>
          <p className="app-subtitle">
            Role, Obligation & Expectation Conflict Engine
          </p>
          <div className="header-controls">
            <button
              className="sidebar-toggle"
              onClick={() => setSidebarCollapsed(!sidebarCollapsed)}
              title={sidebarCollapsed ? 'Expand Sidebar' : 'Collapse Sidebar'}
            >
              {sidebarCollapsed ? '▶' : '◀'}
            </button>
          </div>
        </div>
      </header>

      <div className="app-content">
        {/* Sidebar */}
        <aside className={`app-sidebar ${sidebarCollapsed ? 'collapsed' : ''}`}>
          {/* View Selector */}
          <div className="sidebar-section">
            <h3>Views</h3>
            <div className="view-selector">
              {views.map(view => (
                <button
                  key={view.id}
                  className={`view-button ${activeView === view.id ? 'active' : ''}`}
                  onClick={() => setActiveView(view.id)}
                  title={view.name}
                >
                  {view.name}
                </button>
              ))}
            </div>
          </div>

          {/* Control Panels */}
          <div className="sidebar-section">
            <h3>Controls</h3>
            <div className="panel-selector">
              {panels.map(panel => (
                <div key={panel.id} className="panel-item">
                  <button
                    className="panel-toggle"
                    onClick={() => {
                      // Panel toggle logic would go here
                      console.log(`Toggle panel: ${panel.name}`);
                    }}
                  >
                    {panel.name}
                  </button>
                </div>
              ))}
            </div>
          </div>

          {/* Status Indicators */}
          <div className="sidebar-section">
            <h3>Status</h3>
            <div className="status-indicators">
              <div className="status-item">
                <span className="status-label">Actors:</span>
                <span className="status-value">{actors.actors.length}</span>
              </div>
              <div className="status-item">
                <span className="status-label">Roles:</span>
                <span className="status-value">{roles.roles.length}</span>
              </div>
              <div className="status-item">
                <span className="status-label">Simulation:</span>
                <span className={`status-value ${simulationState?.status || 'inactive'}`}>
                  {simulationState?.status || 'Inactive'}
                </span>
              </div>
              {simulationState && (
                <div className="status-item">
                  <span className="status-label">Step:</span>
                  <span className="status-value">{simulationState.current_step}</span>
                </div>
              )}
            </div>
          </div>
        </aside>

        {/* Main Content Area */}
        <main className="app-main">
          {/* View Container */}
          <div className="view-container">
            <CurrentViewComponent
              simulationState={simulationState}
              analyticsData={analyticsData}
              onSimulationUpdate={handleSimulationUpdate}
            />
          </div>

          {/* Control Panels Overlay */}
          <div className="panels-overlay">
            {/* Actor Panel */}
            <ActorPanel
              actors={actors.actors}
              onActorUpdate={actors.updateActor}
              onActorCreate={actors.createActor}
            />

            {/* Role Panel */}
            <RolePanel
              roles={roles.roles}
              actors={actors.actors}
              onRoleUpdate={roles.updateRole}
              onRoleCreate={roles.createRole}
            />

            {/* Context Panel */}
            <ContextPanel
              contexts={contexts.contexts}
              onContextUpdate={contexts.updateContext}
              onContextCreate={contexts.createContext}
              onContextActivate={contexts.activateContext}
            />

            {/* Scenario Panel */}
            <ScenarioPanel
              scenarios={simulation.scenarios}
              onScenarioCreate={simulation.createScenario}
              onScenarioRun={simulation.runScenario}
            />

            {/* Simulation Panel */}
            <SimulationPanel
              simulationState={simulationState}
              onSimulationControl={simulation.controlSimulation}
              onSimulationStep={simulation.stepSimulation}
            />

            {/* Analytics Panel */}
            <AnalyticsPanel
              analyticsData={analyticsData}
              onAnalyticsRequest={analytics.requestAnalytics}
              onVisualizationRequest={analytics.requestVisualization}
            />
          </div>
        </main>
      </div>

      {/* Footer */}
      <footer className="app-footer">
        <div className="footer-content">
          <p>
            TensionField v1.0.0 - Advanced Role Conflict Simulation Engine
          </p>
          <div className="footer-links">
            <a href="/docs" target="_blank" rel="noopener noreferrer">API Docs</a>
            <a href="/health">System Health</a>
            <a href="https://github.com/tensionfield" target="_blank" rel="noopener noreferrer">GitHub</a>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default App;
