import React, { useState, useMemo } from 'react';
import './InfoPanel.css';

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

interface InfoPanelProps {
  simulationState: SimulationState | null;
  analyticsData: AnalyticsData | null;
  selectedEntity: any;
  onEntitySelect: (entity: any) => void;
}

interface EntityInfo {
  id: string;
  name: string;
  type: 'actor' | 'role' | 'obligation' | 'context';
  status: string;
  metrics: Record<string, number | string>;
  relationships: string[];
  alerts: string[];
}

const InfoPanel: React.FC<InfoPanelProps> = ({
  simulationState,
  analyticsData,
  selectedEntity,
  onEntitySelect
}) => {
  const [activeTab, setActiveTab] = useState<'overview' | 'entities' | 'analytics' | 'alerts'>('overview');
  const [searchTerm, setSearchTerm] = useState<string>('');
  const [filterType, setFilterType] = useState<'all' | 'actor' | 'role' | 'obligation' | 'context'>('all');

  // Extract entity information
  const entityInfo = useMemo(() => {
    const entities: EntityInfo[] = [];

    if (!simulationState) return entities;

    // Actor info
    if (simulationState.actor_state) {
      const actor = simulationState.actor_state;
      entities.push({
        id: actor.actor_id || 'actor_1',
        name: actor.name || 'Primary Actor',
        type: 'actor',
        status: actor.status || 'active',
        metrics: {
          capacity: actor.capacity || 0,
          resilience: actor.resilience || 0,
          identity_coherence: actor.identity_coherence || 0,
          wellbeing: actor.wellbeing || 0
        },
        relationships: [],
        alerts: []
      });
    }

    // Role info
    Object.entries(simulationState.role_states || {}).forEach(([roleId, role]: [string, any]) => {
      entities.push({
        id: roleId,
        name: role.name || `Role ${roleId}`,
        type: 'role',
        status: role.status || 'active',
        metrics: {
          priority: role.priority || 0,
          load: role.current_load || 0,
          stability: role.stability || 0,
          fulfillment_rate: role.fulfillment_rate || 0
        },
        relationships: role.assigned_actors || [],
        alerts: role.alerts || []
      });
    });

    // Obligation info
    Object.entries(simulationState.obligation_states || {}).forEach(([oblId, obligation]: [string, any]) => {
      entities.push({
        id: oblId,
        name: obligation.name || `Obligation ${oblId}`,
        type: 'obligation',
        status: obligation.lifecycle_stage?.value || 'active',
        metrics: {
          load: obligation.base_load || 0,
          priority: obligation.priority_boost || 0,
          tension_generated: obligation.tension_generated || 0,
          deadline: obligation.deadline || 'none'
        },
        relationships: obligation.assigned_roles || [],
        alerts: obligation.alerts || []
      });
    });

    return entities;
  }, [simulationState]);

  // Filter entities based on search and type
  const filteredEntities = useMemo(() => {
    return entityInfo.filter(entity => {
      const matchesSearch = entity.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
                           entity.id.toLowerCase().includes(searchTerm.toLowerCase());
      const matchesType = filterType === 'all' || entity.type === filterType;
      return matchesSearch && matchesType;
    });
  }, [entityInfo, searchTerm, filterType]);

  // Calculate overview statistics
  const overviewStats = useMemo(() => {
    if (!simulationState) return null;

    const roles = Object.values(simulationState.role_states || {});
    const obligations = Object.values(simulationState.obligation_states || {});

    return {
      totalRoles: roles.length,
      activeRoles: roles.filter((r: any) => r.status === 'active').length,
      totalObligations: obligations.length,
      fulfilledObligations: obligations.filter((o: any) => o.lifecycle_stage?.value === 'completed').length,
      totalTension: simulationState.total_tension,
      activeConflicts: simulationState.active_conflicts?.length || 0,
      simulationStep: simulationState.current_step
    };
  }, [simulationState]);

  // Get analytics insights
  const analyticsInsights = useMemo(() => {
    if (!analyticsData) return [];

    const insights: Array<{type: 'info' | 'warning' | 'danger', message: string}> = [];

    // Tension analytics
    if (analyticsData.results?.tension_analytics) {
      const tension = analyticsData.results.tension_analytics;
      if (tension.total_tension > 2.0) {
        insights.push({
          type: 'danger',
          message: `Critical tension level: ${tension.total_tension.toFixed(2)}`
        });
      } else if (tension.total_tension > 1.0) {
        insights.push({
          type: 'warning',
          message: `High tension level: ${tension.total_tension.toFixed(2)}`
        });
      }
    }

    // Fulfillment analytics
    if (analyticsData.results?.fulfillment_analytics) {
      const fulfillment = analyticsData.results.fulfillment_analytics;
      if (fulfillment.overall_fulfillment_rate < 0.5) {
        insights.push({
          type: 'danger',
          message: `Low fulfillment rate: ${(fulfillment.overall_fulfillment_rate * 100).toFixed(1)}%`
        });
      }
    }

    // Identity strain analytics
    if (analyticsData.results?.identity_strain) {
      const strain = analyticsData.results.identity_strain;
      if (strain.average_strain > 0.7) {
        insights.push({
          type: 'danger',
          message: `High identity strain: ${(strain.average_strain * 100).toFixed(1)}%`
        });
      }
    }

    return insights;
  }, [analyticsData]);

  // Get alerts
  const alerts = useMemo(() => {
    const allAlerts: Array<{level: 'low' | 'medium' | 'high' | 'critical', message: string, entityId: string}> = [];

    entityInfo.forEach(entity => {
      entity.alerts.forEach(alert => {
        allAlerts.push({
          level: getAlertLevel(alert),
          message: alert,
          entityId: entity.id
        });
      });
    });

    // Add system-level alerts
    if (simulationState?.total_tension > 2.5) {
      allAlerts.push({
        level: 'critical',
        message: 'System tension overload detected',
        entityId: 'system'
      });
    }

    if (simulationState?.active_conflicts && simulationState.active_conflicts.length > 3) {
      allAlerts.push({
        level: 'high',
        message: 'Multiple active conflicts detected',
        entityId: 'system'
      });
    }

    return allAlerts.sort((a, b) => {
      const levelOrder = { critical: 4, high: 3, medium: 2, low: 1 };
      return levelOrder[b.level] - levelOrder[a.level];
    });
  }, [entityInfo, simulationState]);

  const getAlertLevel = (alert: string): 'low' | 'medium' | 'high' | 'critical' => {
    if (alert.toLowerCase().includes('critical') || alert.toLowerCase().includes('overload')) {
      return 'critical';
    }
    if (alert.toLowerCase().includes('high') || alert.toLowerCase().includes('multiple')) {
      return 'high';
    }
    if (alert.toLowerCase().includes('medium') || alert.toLowerCase().includes('moderate')) {
      return 'medium';
    }
    return 'low';
  };

  const getStatusColor = (status: string): string => {
    switch (status.toLowerCase()) {
      case 'active': return '#28a745';
      case 'completed': return '#17a2b8';
      case 'failed': return '#dc3545';
      case 'stressed': return '#ffc107';
      case 'collapsing': return '#fd7e14';
      case 'collapsed': return '#dc3545';
      default: return '#6c757d';
    }
  };

  const getEntityIcon = (type: string): string => {
    switch (type) {
      case 'actor': return '👤';
      case 'role': return '🎭';
      case 'obligation': return '📋';
      case 'context': return '🌐';
      default: return '❓';
    }
  };

  return (
    <div className="info-panel">
      {/* Tab Navigation */}
      <div className="tab-navigation">
        <button
          className={`tab-btn ${activeTab === 'overview' ? 'active' : ''}`}
          onClick={() => setActiveTab('overview')}
        >
          📊 Overview
        </button>
        <button
          className={`tab-btn ${activeTab === 'entities' ? 'active' : ''}`}
          onClick={() => setActiveTab('entities')}
        >
          🔍 Entities
        </button>
        <button
          className={`tab-btn ${activeTab === 'analytics' ? 'active' : ''}`}
          onClick={() => setActiveTab('analytics')}
        >
          📈 Analytics
        </button>
        <button
          className={`tab-btn ${activeTab === 'alerts' ? 'active' : ''}`}
          onClick={() => setActiveTab('alerts')}
        >
          ⚠️ Alerts ({alerts.length})
        </button>
      </div>

      {/* Tab Content */}
      <div className="tab-content">
        {activeTab === 'overview' && (
          <div className="overview-tab">
            <h3>Simulation Overview</h3>

            {overviewStats && (
              <div className="stats-grid">
                <div className="stat-card">
                  <div className="stat-icon">🎭</div>
                  <div className="stat-content">
                    <div className="stat-value">{overviewStats.totalRoles}</div>
                    <div className="stat-label">Total Roles</div>
                    <div className="stat-subtext">{overviewStats.activeRoles} active</div>
                  </div>
                </div>

                <div className="stat-card">
                  <div className="stat-icon">📋</div>
                  <div className="stat-content">
                    <div className="stat-value">{overviewStats.totalObligations}</div>
                    <div className="stat-label">Obligations</div>
                    <div className="stat-subtext">{overviewStats.fulfilledObligations} fulfilled</div>
                  </div>
                </div>

                <div className="stat-card">
                  <div className="stat-icon">⚡</div>
                  <div className="stat-content">
                    <div className="stat-value">{overviewStats.totalTension.toFixed(2)}</div>
                    <div className="stat-label">Total Tension</div>
                    <div className="stat-subtext">Step {overviewStats.simulationStep}</div>
                  </div>
                </div>

                <div className="stat-card">
                  <div className="stat-icon">⚔️</div>
                  <div className="stat-content">
                    <div className="stat-value">{overviewStats.activeConflicts}</div>
                    <div className="stat-label">Active Conflicts</div>
                    <div className="stat-subtext">Currently</div>
                  </div>
                </div>
              </div>
            )}

            {/* System Health Indicator */}
            <div className="health-indicator">
              <h4>System Health</h4>
              <div className="health-bar">
                <div
                  className="health-fill"
                  style={{
                    width: `${Math.max(0, Math.min(100, (1 - (simulationState?.total_tension || 0) / 3) * 100))}%`,
                    backgroundColor: (simulationState?.total_tension || 0) > 2 ? '#dc3545' :
                                   (simulationState?.total_tension || 0) > 1 ? '#ffc107' : '#28a745'
                  }}
                ></div>
              </div>
              <div className="health-labels">
                <span>Critical</span>
                <span>Stable</span>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'entities' && (
          <div className="entities-tab">
            <h3>Entity Browser</h3>

            {/* Search and Filter */}
            <div className="entity-controls">
              <div className="search-box">
                <input
                  type="text"
                  placeholder="Search entities..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                />
                <span className="search-icon">🔍</span>
              </div>

              <div className="filter-controls">
                <label>Filter by type:</label>
                <select value={filterType} onChange={(e) => setFilterType(e.target.value as any)}>
                  <option value="all">All Types</option>
                  <option value="actor">Actors</option>
                  <option value="role">Roles</option>
                  <option value="obligation">Obligations</option>
                  <option value="context">Contexts</option>
                </select>
              </div>
            </div>

            {/* Entity List */}
            <div className="entity-list">
              {filteredEntities.map(entity => (
                <div
                  key={entity.id}
                  className={`entity-item ${selectedEntity?.id === entity.id ? 'selected' : ''}`}
                  onClick={() => onEntitySelect(entity)}
                >
                  <div className="entity-header">
                    <span className="entity-icon">{getEntityIcon(entity.type)}</span>
                    <span className="entity-name">{entity.name}</span>
                    <span
                      className="entity-status"
                      style={{ backgroundColor: getStatusColor(entity.status) }}
                    >
                      {entity.status}
                    </span>
                  </div>

                  <div className="entity-metrics">
                    {Object.entries(entity.metrics).slice(0, 3).map(([key, value]) => (
                      <div key={key} className="metric">
                        <span className="metric-label">{key.replace('_', ' ')}:</span>
                        <span className="metric-value">
                          {typeof value === 'number' ? value.toFixed(2) : value}
                        </span>
                      </div>
                    ))}
                  </div>

                  {entity.relationships.length > 0 && (
                    <div className="entity-relationships">
                      <span className="relationships-label">Related:</span>
                      <span className="relationships-count">{entity.relationships.length} entities</span>
                    </div>
                  )}
                </div>
              ))}

              {filteredEntities.length === 0 && (
                <div className="no-results">
                  No entities found matching your criteria.
                </div>
              )}
            </div>
          </div>
        )}

        {activeTab === 'analytics' && (
          <div className="analytics-tab">
            <h3>Analytics Insights</h3>

            {analyticsInsights.length > 0 ? (
              <div className="insights-list">
                {analyticsInsights.map((insight, index) => (
                  <div key={index} className={`insight-item ${insight.type}`}>
                    <span className="insight-icon">
                      {insight.type === 'danger' ? '🚨' :
                       insight.type === 'warning' ? '⚠️' : 'ℹ️'}
                    </span>
                    <span className="insight-message">{insight.message}</span>
                  </div>
                ))}
              </div>
            ) : (
              <div className="no-insights">
                No analytics insights available at this time.
              </div>
            )}

            {/* Analytics Summary */}
            {analyticsData && (
              <div className="analytics-summary">
                <h4>Analytics Summary</h4>
                <div className="summary-stats">
                  {analyticsData.results?.tension_analytics && (
                    <div className="summary-item">
                      <label>Tension Peaks:</label>
                      <span>{analyticsData.results.tension_analytics.tension_peaks?.length || 0}</span>
                    </div>
                  )}
                  {analyticsData.results?.fulfillment_analytics && (
                    <div className="summary-item">
                      <label>Fulfillment Rate:</label>
                      <span>
                        {((analyticsData.results.fulfillment_analytics.overall_fulfillment_rate || 0) * 100).toFixed(1)}%
                      </span>
                    </div>
                  )}
                  {analyticsData.results?.identity_strain && (
                    <div className="summary-item">
                      <label>Avg Strain:</label>
                      <span>
                        {((analyticsData.results.identity_strain.average_strain || 0) * 100).toFixed(1)}%
                      </span>
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
        )}

        {activeTab === 'alerts' && (
          <div className="alerts-tab">
            <h3>System Alerts</h3>

            {alerts.length > 0 ? (
              <div className="alerts-list">
                {alerts.map((alert, index) => (
                  <div key={index} className={`alert-item ${alert.level}`}>
                    <div className="alert-header">
                      <span className="alert-level">{alert.level.toUpperCase()}</span>
                      <span className="alert-entity">{alert.entityId}</span>
                    </div>
                    <div className="alert-message">{alert.message}</div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="no-alerts">
                ✅ No active alerts. System is operating normally.
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default InfoPanel;
