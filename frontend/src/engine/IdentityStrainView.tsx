import React, { useState, useEffect, useRef, useMemo } from 'react';
import './IdentityStrainView.css';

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

interface IdentityStrainViewProps {
  simulationState: SimulationState | null;
  analyticsData: AnalyticsData | null;
  onSimulationUpdate: (state: SimulationState) => void;
}

interface StrainDataPoint {
  step: number;
  strainLevel: number;
  coherenceLevel: number;
  contributingFactors: {
    role_conflicts: number;
    obligation_pressure: number;
    context_intensity: number;
    identity_goals: number;
  };
  riskLevel: 'low' | 'moderate' | 'high' | 'critical';
}

interface StrainIndicator {
  id: string;
  name: string;
  value: number;
  threshold: number;
  color: string;
  trend: 'stable' | 'increasing' | 'decreasing';
}

const IdentityStrainView: React.FC<IdentityStrainViewProps> = ({
  simulationState,
  analyticsData,
  onSimulationUpdate
}) => {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [selectedIndicator, setSelectedIndicator] = useState<string | null>(null);
  const [viewMode, setViewMode] = useState<'gauge' | 'timeline' | 'radar'>('gauge');
  const [timeRange, setTimeRange] = useState<'recent' | 'all'>('recent');
  const [showTrends, setShowTrends] = useState<boolean>(true);
  const [alertThreshold, setAlertThreshold] = useState<number>(0.7);
  const [animationSpeed, setAnimationSpeed] = useState<number>(1);

  // Generate strain data from simulation state
  const strainData = useMemo(() => {
    const data: StrainDataPoint[] = [];

    if (!simulationState?.actor_state) return data;

    const actor = simulationState.actor_state;
    const currentStep = simulationState.current_step;

    // Generate historical data (simplified - in real implementation would track over time)
    for (let step = Math.max(0, currentStep - 50); step <= currentStep; step++) {
      const progress = (currentStep - step) / Math.max(currentStep, 1);
      const baseStrain = actor.identity_strain || 0;

      // Calculate contributing factors
      const roleConflicts = (simulationState.active_conflicts?.length || 0) * 0.1;
      const obligationPressure = Object.values(simulationState.obligation_states || {}).length * 0.05;
      const contextIntensity = 0.2; // Simplified
      const identityGoals = 0.1; // Simplified

      const strainLevel = Math.min(1.0, baseStrain + roleConflicts + obligationPressure + contextIntensity - progress * 0.1);
      const coherenceLevel = Math.max(0.0, (actor.identity_coherence || 1.0) - strainLevel * 0.3);

      // Determine risk level
      let riskLevel: 'low' | 'moderate' | 'high' | 'critical' = 'low';
      if (strainLevel > 0.8) riskLevel = 'critical';
      else if (strainLevel > 0.6) riskLevel = 'high';
      else if (strainLevel > 0.4) riskLevel = 'moderate';

      data.push({
        step,
        strainLevel,
        coherenceLevel,
        contributingFactors: {
          role_conflicts: roleConflicts,
          obligation_pressure: obligationPressure,
          context_intensity: contextIntensity,
          identity_goals: identityGoals
        },
        riskLevel
      });
    }

    return data;
  }, [simulationState]);

  // Current strain indicators
  const strainIndicators = useMemo(() => {
    if (!simulationState?.actor_state || strainData.length === 0) return [];

    const current = strainData[strainData.length - 1];
    const previous = strainData.length > 1 ? strainData[strainData.length - 2] : current;

    const indicators: StrainIndicator[] = [
      {
        id: 'overall_strain',
        name: 'Overall Strain',
        value: current.strainLevel,
        threshold: alertThreshold,
        color: getStrainColor(current.strainLevel),
        trend: current.strainLevel > previous.strainLevel ? 'increasing' :
               current.strainLevel < previous.strainLevel ? 'decreasing' : 'stable'
      },
      {
        id: 'coherence',
        name: 'Identity Coherence',
        value: current.coherenceLevel,
        threshold: 0.3,
        color: getCoherenceColor(current.coherenceLevel),
        trend: current.coherenceLevel > previous.coherenceLevel ? 'increasing' :
               current.coherenceLevel < previous.coherenceLevel ? 'decreasing' : 'stable'
      },
      {
        id: 'role_conflicts',
        name: 'Role Conflicts',
        value: current.contributingFactors.role_conflicts,
        threshold: 0.5,
        color: current.contributingFactors.role_conflicts > 0.5 ? '#dc3545' : '#ffc107',
        trend: 'stable' // Simplified
      },
      {
        id: 'obligation_pressure',
        name: 'Obligation Pressure',
        value: current.contributingFactors.obligation_pressure,
        threshold: 0.3,
        color: current.contributingFactors.obligation_pressure > 0.3 ? '#dc3545' : '#28a745',
        trend: 'stable' // Simplified
      },
      {
        id: 'context_intensity',
        name: 'Context Intensity',
        value: current.contributingFactors.context_intensity,
        threshold: 0.4,
        color: current.contributingFactors.context_intensity > 0.4 ? '#dc3545' : '#17a2b8',
        trend: 'stable' // Simplified
      },
      {
        id: 'identity_goals',
        name: 'Identity Goals',
        value: current.contributingFactors.identity_goals,
        threshold: 0.2,
        color: current.contributingFactors.identity_goals > 0.2 ? '#6f42c1' : '#e83e8c',
        trend: 'stable' // Simplified
      }
    ];

    return indicators;
  }, [simulationState, strainData, alertThreshold]);

  // Draw visualization
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    // Clear canvas
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    if (viewMode === 'gauge') {
      drawGaugeView(ctx, canvas.width, canvas.height);
    } else if (viewMode === 'timeline') {
      drawTimelineView(ctx, canvas.width, canvas.height);
    } else if (viewMode === 'radar') {
      drawRadarView(ctx, canvas.width, canvas.height);
    }

    // Draw alerts and warnings
    drawAlerts(ctx, canvas.width, canvas.height);
  }, [viewMode, strainIndicators, strainData, showTrends, alertThreshold]);

  const drawGaugeView = (ctx: CanvasRenderingContext2D, width: number, height: number) => {
    const centerX = width / 2;
    const centerY = height / 2;
    const radius = Math.min(width, height) / 3;

    strainIndicators.forEach((indicator, index) => {
      const angle = (index / strainIndicators.length) * 2 * Math.PI - Math.PI / 2;
      const gaugeX = centerX + Math.cos(angle) * radius * 0.7;
      const gaugeY = centerY + Math.sin(angle) * radius * 0.7;
      const gaugeRadius = radius * 0.25;

      // Draw gauge background
      ctx.strokeStyle = '#e9ecef';
      ctx.lineWidth = 8;
      ctx.beginPath();
      ctx.arc(gaugeX, gaugeY, gaugeRadius, 0, 2 * Math.PI);
      ctx.stroke();

      // Draw gauge value
      ctx.strokeStyle = indicator.color;
      ctx.lineWidth = 8;
      ctx.beginPath();
      const valueAngle = indicator.value * 2 * Math.PI;
      ctx.arc(gaugeX, gaugeY, gaugeRadius, -Math.PI / 2, -Math.PI / 2 + valueAngle);
      ctx.stroke();

      // Draw threshold indicator
      ctx.strokeStyle = '#dc3545';
      ctx.lineWidth = 2;
      ctx.beginPath();
      const thresholdAngle = indicator.threshold * 2 * Math.PI;
      ctx.arc(gaugeX, gaugeY, gaugeRadius + 4, -Math.PI / 2 + thresholdAngle - 0.1, -Math.PI / 2 + thresholdAngle + 0.1);
      ctx.stroke();

      // Draw label
      ctx.fillStyle = '#495057';
      ctx.font = '12px Arial';
      ctx.textAlign = 'center';
      ctx.fillText(indicator.name, gaugeX, gaugeY + gaugeRadius + 20);

      // Draw value
      ctx.fillStyle = indicator.color;
      ctx.font = '14px Arial';
      ctx.fillText(`${(indicator.value * 100).toFixed(0)}%`, gaugeX, gaugeY + 5);

      // Draw trend indicator
      if (showTrends && indicator.trend !== 'stable') {
        const trendSymbol = indicator.trend === 'increasing' ? '↗' : '↘';
        const trendColor = indicator.trend === 'increasing' ? '#dc3545' : '#28a745';
        ctx.fillStyle = trendColor;
        ctx.font = '16px Arial';
        ctx.fillText(trendSymbol, gaugeX + gaugeRadius + 10, gaugeY - gaugeRadius + 10);
      }
    });

    // Draw center info
    if (strainData.length > 0) {
      const current = strainData[strainData.length - 1];
      ctx.fillStyle = '#495057';
      ctx.font = '16px Arial';
      ctx.textAlign = 'center';
      ctx.fillText(`Risk Level: ${current.riskLevel.toUpperCase()}`, centerX, centerY - 10);

      ctx.fillStyle = getRiskColor(current.riskLevel);
      ctx.beginPath();
      ctx.arc(centerX, centerY + 20, 8, 0, 2 * Math.PI);
      ctx.fill();
    }
  };

  const drawTimelineView = (ctx: CanvasRenderingContext2D, width: number, height: number) => {
    const margin = 60;
    const plotWidth = width - 2 * margin;
    const plotHeight = height - 2 * margin;

    if (strainData.length === 0) return;

    const maxStep = Math.max(...strainData.map(d => d.step));
    const minStep = Math.min(...strainData.map(d => d.step));

    // Draw axes
    ctx.strokeStyle = '#495057';
    ctx.lineWidth = 1;

    // X-axis (time)
    ctx.beginPath();
    ctx.moveTo(margin, height - margin);
    ctx.lineTo(width - margin, height - margin);
    ctx.stroke();

    // Y-axis (strain)
    ctx.beginPath();
    ctx.moveTo(margin, margin);
    ctx.lineTo(margin, height - margin);
    ctx.stroke();

    // Axis labels
    ctx.fillStyle = '#6c757d';
    ctx.font = '12px Arial';
    ctx.textAlign = 'center';
    ctx.fillText('Time Steps', width / 2, height - 20);

    ctx.save();
    ctx.translate(20, height / 2);
    ctx.rotate(-Math.PI / 2);
    ctx.fillText('Strain Level', 0, 0);
    ctx.restore();

    // Draw grid lines
    ctx.strokeStyle = '#f1f3f4';
    ctx.lineWidth = 1;

    for (let i = 0; i <= 10; i++) {
      // Horizontal grid lines
      const y = margin + (i / 10) * plotHeight;
      ctx.beginPath();
      ctx.moveTo(margin, y);
      ctx.lineTo(width - margin, y);
      ctx.stroke();

      // Y-axis labels
      ctx.fillStyle = '#6c757d';
      ctx.font = '10px Arial';
      ctx.textAlign = 'right';
      ctx.fillText(`${(1 - i / 10).toFixed(1)}`, margin - 5, y + 3);
    }

    // Draw strain line
    ctx.strokeStyle = '#dc3545';
    ctx.lineWidth = 3;
    ctx.beginPath();

    strainData.forEach((point, index) => {
      const x = margin + ((point.step - minStep) / Math.max(maxStep - minStep, 1)) * plotWidth;
      const y = margin + (1 - point.strainLevel) * plotHeight;

      if (index === 0) {
        ctx.moveTo(x, y);
      } else {
        ctx.lineTo(x, y);
      }
    });
    ctx.stroke();

    // Draw coherence line
    ctx.strokeStyle = '#28a745';
    ctx.lineWidth = 2;
    ctx.setLineDash([5, 5]);
    ctx.beginPath();

    strainData.forEach((point, index) => {
      const x = margin + ((point.step - minStep) / Math.max(maxStep - minStep, 1)) * plotWidth;
      const y = margin + (1 - point.coherenceLevel) * plotHeight;

      if (index === 0) {
        ctx.moveTo(x, y);
      } else {
        ctx.lineTo(x, y);
      }
    });
    ctx.stroke();
    ctx.setLineDash([]);

    // Legend
    ctx.fillStyle = '#495057';
    ctx.font = '12px Arial';
    ctx.textAlign = 'left';
    ctx.fillText('Strain Level', width - margin - 100, margin + 20);
    ctx.fillText('Coherence Level', width - margin - 100, margin + 40);

    ctx.strokeStyle = '#dc3545';
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(width - margin - 120, margin + 15);
    ctx.lineTo(width - margin - 80, margin + 15);
    ctx.stroke();

    ctx.strokeStyle = '#28a745';
    ctx.lineWidth = 2;
    ctx.setLineDash([5, 5]);
    ctx.beginPath();
    ctx.moveTo(width - margin - 120, margin + 35);
    ctx.lineTo(width - margin - 80, margin + 35);
    ctx.stroke();
    ctx.setLineDash([]);
  };

  const drawRadarView = (ctx: CanvasRenderingContext2D, width: number, height: number) => {
    const centerX = width / 2;
    const centerY = height / 2;
    const radius = Math.min(width, height) / 3;

    const numIndicators = strainIndicators.length;
    const angleStep = (2 * Math.PI) / numIndicators;

    // Draw radar background
    ctx.strokeStyle = '#e9ecef';
    ctx.lineWidth = 1;

    // Draw concentric circles
    for (let i = 1; i <= 5; i++) {
      ctx.beginPath();
      ctx.arc(centerX, centerY, (radius * i) / 5, 0, 2 * Math.PI);
      ctx.stroke();

      // Circle labels
      ctx.fillStyle = '#6c757d';
      ctx.font = '10px Arial';
      ctx.textAlign = 'center';
      ctx.fillText(`${(i / 5).toFixed(1)}`, centerX, centerY - (radius * i) / 5 - 5);
    }

    // Draw radial lines
    for (let i = 0; i < numIndicators; i++) {
      const angle = i * angleStep - Math.PI / 2;
      const endX = centerX + Math.cos(angle) * radius;
      const endY = centerY + Math.sin(angle) * radius;

      ctx.beginPath();
      ctx.moveTo(centerX, centerY);
      ctx.lineTo(endX, endY);
      ctx.stroke();

      // Label
      const labelX = centerX + Math.cos(angle) * (radius + 30);
      const labelY = centerY + Math.sin(angle) * (radius + 30);
      ctx.fillStyle = '#495057';
      ctx.font = '12px Arial';
      ctx.textAlign = 'center';
      ctx.fillText(strainIndicators[i].name, labelX, labelY);
    }

    // Draw strain polygon
    ctx.strokeStyle = '#dc3545';
    ctx.lineWidth = 2;
    ctx.fillStyle = 'rgba(220, 53, 69, 0.2)';
    ctx.beginPath();

    strainIndicators.forEach((indicator, index) => {
      const angle = index * angleStep - Math.PI / 2;
      const distance = indicator.value * radius;
      const x = centerX + Math.cos(angle) * distance;
      const y = centerY + Math.sin(angle) * distance;

      if (index === 0) {
        ctx.moveTo(x, y);
      } else {
        ctx.lineTo(x, y);
      }
    });
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    // Draw threshold polygon
    ctx.strokeStyle = '#ffc107';
    ctx.lineWidth = 1;
    ctx.setLineDash([5, 5]);
    ctx.beginPath();

    strainIndicators.forEach((indicator, index) => {
      const angle = index * angleStep - Math.PI / 2;
      const distance = indicator.threshold * radius;
      const x = centerX + Math.cos(angle) * distance;
      const y = centerY + Math.sin(angle) * distance;

      if (index === 0) {
        ctx.moveTo(x, y);
      } else {
        ctx.lineTo(x, y);
      }
    });
    ctx.closePath();
    ctx.stroke();
    ctx.setLineDash([]);
  };

  const drawAlerts = (ctx: CanvasRenderingContext2D, width: number, height: number) => {
    if (!simulationState?.actor_state) return;

    const alerts: string[] = [];
    const currentStrain = strainData[strainData.length - 1]?.strainLevel || 0;

    if (currentStrain > alertThreshold) {
      alerts.push(`⚠️ High strain level: ${(currentStrain * 100).toFixed(0)}%`);
    }

    if (currentStrain > 0.8) {
      alerts.push('🚨 Critical strain - Identity crisis imminent');
    }

    // Draw alerts
    ctx.fillStyle = '#dc3545';
    ctx.font = '14px Arial';
    ctx.textAlign = 'left';

    alerts.forEach((alert, index) => {
      ctx.fillText(alert, 10, 30 + index * 20);
    });
  };

  // Helper functions
  const getStrainColor = (strain: number): string => {
    if (strain > 0.8) return '#dc3545'; // Red - critical
    if (strain > 0.6) return '#fd7e14'; // Orange - high
    if (strain > 0.4) return '#ffc107'; // Yellow - moderate
    return '#28a745'; // Green - low
  };

  const getCoherenceColor = (coherence: number): string => {
    if (coherence < 0.3) return '#dc3545'; // Red - low coherence
    if (coherence < 0.6) return '#ffc107'; // Yellow - moderate
    return '#28a745'; // Green - high coherence
  };

  const getRiskColor = (riskLevel: string): string => {
    switch (riskLevel) {
      case 'critical': return '#dc3545';
      case 'high': return '#fd7e14';
      case 'moderate': return '#ffc107';
      default: return '#28a745';
    }
  };

  // Mouse event handlers
  const handleMouseMove = (event: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const rect = canvas.getBoundingClientRect();
    const mouseX = event.clientX - rect.left;
    const mouseY = event.clientY - rect.top;

    // Check for hovering over indicators
    if (viewMode === 'gauge') {
      const centerX = canvas.width / 2;
      const centerY = canvas.height / 2;
      const radius = Math.min(canvas.width, canvas.height) / 3;

      let hovered = null;
      strainIndicators.forEach((indicator, index) => {
        const angle = (index / strainIndicators.length) * 2 * Math.PI - Math.PI / 2;
        const gaugeX = centerX + Math.cos(angle) * radius * 0.7;
        const gaugeY = centerY + Math.sin(angle) * radius * 0.7;
        const gaugeRadius = radius * 0.25;

        const distance = Math.sqrt((mouseX - gaugeX) ** 2 + (mouseY - gaugeY) ** 2);
        if (distance <= gaugeRadius + 10) {
          hovered = indicator.id;
        }
      });

      setSelectedIndicator(hovered);
    }
  };

  const handleMouseClick = (event: React.MouseEvent<HTMLCanvasElement>) => {
    // Handle clicks on indicators
    setSelectedIndicator(selectedIndicator);
  };

  // Statistics
  const strainStats = useMemo(() => {
    if (strainData.length === 0) return null;

    const strains = strainData.map(d => d.strainLevel);
    const coherences = strainData.map(d => d.coherenceLevel);

    return {
      currentStrain: strains[strains.length - 1],
      averageStrain: strains.reduce((a, b) => a + b, 0) / strains.length,
      maxStrain: Math.max(...strains),
      currentCoherence: coherences[coherences.length - 1],
      averageCoherence: coherences.reduce((a, b) => a + b, 0) / coherences.length,
      minCoherence: Math.min(...coherences),
      riskLevel: strainData[strainData.length - 1].riskLevel
    };
  }, [strainData]);

  const selectedIndicatorData = selectedIndicator ?
    strainIndicators.find(i => i.id === selectedIndicator) : null;

  return (
    <div className="identity-strain-view">
      {/* Controls */}
      <div className="strain-controls">
        <div className="control-group">
          <label>View Mode:</label>
          <select value={viewMode} onChange={(e) => setViewMode(e.target.value as any)}>
            <option value="gauge">Gauge View</option>
            <option value="timeline">Timeline</option>
            <option value="radar">Radar Chart</option>
          </select>
        </div>

        <div className="control-group">
          <label>Time Range:</label>
          <select value={timeRange} onChange={(e) => setTimeRange(e.target.value as any)}>
            <option value="recent">Recent</option>
            <option value="all">All Time</option>
          </select>
        </div>

        <div className="control-group">
          <label>
            <input
              type="checkbox"
              checked={showTrends}
              onChange={(e) => setShowTrends(e.target.checked)}
            />
            Show Trends
          </label>
        </div>

        <div className="control-group">
          <label>Alert Threshold:</label>
          <input
            type="range"
            min="0.1"
            max="1.0"
            step="0.1"
            value={alertThreshold}
            onChange={(e) => setAlertThreshold(parseFloat(e.target.value))}
          />
          <span>{(alertThreshold * 100).toFixed(0)}%</span>
        </div>

        <div className="control-group">
          <label>Animation Speed:</label>
          <input
            type="range"
            min="0.1"
            max="2"
            step="0.1"
            value={animationSpeed}
            onChange={(e) => setAnimationSpeed(parseFloat(e.target.value))}
          />
        </div>
      </div>

      {/* Main Canvas */}
      <div className="strain-canvas-container">
        <canvas
          ref={canvasRef}
          width={600}
          height={400}
          onMouseMove={handleMouseMove}
          onClick={handleMouseClick}
          className="strain-canvas"
        />
      </div>

      {/* Statistics Panel */}
      {strainStats && (
        <div className="strain-stats">
          <h4>Identity Strain Statistics</h4>
          <div className="stats-grid">
            <div className="stat-item">
              <label>Current Strain:</label>
              <span className={`value-${getStrainColor(strainStats.currentStrain).replace('#', '')}`}>
                {(strainStats.currentStrain * 100).toFixed(1)}%
              </span>
            </div>
            <div className="stat-item">
              <label>Average Strain:</label>
              <span>{(strainStats.averageStrain * 100).toFixed(1)}%</span>
            </div>
            <div className="stat-item">
              <label>Max Strain:</label>
              <span>{(strainStats.maxStrain * 100).toFixed(1)}%</span>
            </div>
            <div className="stat-item">
              <label>Current Coherence:</label>
              <span className={`value-${getCoherenceColor(strainStats.currentCoherence).replace('#', '')}`}>
                {(strainStats.currentCoherence * 100).toFixed(1)}%
              </span>
            </div>
            <div className="stat-item">
              <label>Average Coherence:</label>
              <span>{(strainStats.averageCoherence * 100).toFixed(1)}%</span>
            </div>
            <div className="stat-item">
              <label>Min Coherence:</label>
              <span>{(strainStats.minCoherence * 100).toFixed(1)}%</span>
            </div>
            <div className="stat-item">
              <label>Risk Level:</label>
              <span className={`risk-${strainStats.riskLevel}`}>
                {strainStats.riskLevel.toUpperCase()}
              </span>
            </div>
          </div>
        </div>
      )}

      {/* Indicator Details Panel */}
      {selectedIndicatorData && (
        <div className="indicator-details-panel">
          <h4>{selectedIndicatorData.name}</h4>
          <div className="indicator-details">
            <div className="detail-item">
              <label>Current Value:</label>
              <span style={{ color: selectedIndicatorData.color }}>
                {(selectedIndicatorData.value * 100).toFixed(1)}%
              </span>
            </div>
            <div className="detail-item">
              <label>Threshold:</label>
              <span>{(selectedIndicatorData.threshold * 100).toFixed(1)}%</span>
            </div>
            <div className="detail-item">
              <label>Trend:</label>
              <span className={`trend-${selectedIndicatorData.trend}`}>
                {selectedIndicatorData.trend.toUpperCase()}
              </span>
            </div>
            <div className="detail-item">
              <label>Status:</label>
              <span className={selectedIndicatorData.value > selectedIndicatorData.threshold ? 'status-alert' : 'status-normal'}>
                {selectedIndicatorData.value > selectedIndicatorData.threshold ? 'ABOVE THRESHOLD' : 'NORMAL'}
              </span>
            </div>
          </div>
        </div>
      )}

      {/* Analytics Insights */}
      {analyticsData && analyticsData.results?.identity_strain && (
        <div className="analytics-insights">
          <h4>Identity Strain Analytics Insights</h4>
          <div className="insights-list">
            {analyticsData.results.identity_strain.average_strain > 0.7 && (
              <div className="insight danger">
                🚨 High average strain level - Risk of identity crisis
              </div>
            )}
            {analyticsData.results.identity_strain.strain_triggers?.length > 0 && (
              <div className="insight warning">
                ⚠️ {analyticsData.results.identity_strain.strain_triggers.length} strain triggers identified
              </div>
            )}
            {analyticsData.results.identity_strain.recovery_time && (
              <div className="insight info">
                ⏱️ Estimated recovery time: {analyticsData.results.identity_strain.recovery_time} steps
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default IdentityStrainView;
