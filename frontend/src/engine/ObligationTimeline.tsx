import React, { useState, useEffect, useRef, useMemo } from 'react';
import './ObligationTimeline.css';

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

interface ObligationTimelineProps {
  simulationState: SimulationState | null;
  analyticsData: AnalyticsData | null;
  onSimulationUpdate: (state: SimulationState) => void;
}

interface TimelineEvent {
  id: string;
  obligationId: string;
  name: string;
  startTime: number;
  endTime: number | null;
  status: 'active' | 'completed' | 'failed' | 'overdue';
  load: number;
  priority: number;
  tensionGenerated: number;
  assignedRoles: string[];
  color: string;
}

interface TimelineLane {
  id: string;
  name: string;
  events: TimelineEvent[];
  color: string;
}

const ObligationTimeline: React.FC<ObligationTimelineProps> = ({
  simulationState,
  analyticsData,
  onSimulationUpdate
}) => {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [selectedEvent, setSelectedEvent] = useState<TimelineEvent | null>(null);
  const [timeRange, setTimeRange] = useState<{start: number, end: number}>({start: 0, end: 100});
  const [viewMode, setViewMode] = useState<'timeline' | 'gantt' | 'load'>('timeline');
  const [showCompleted, setShowCompleted] = useState<boolean>(true);
  const [showFailed, setShowFailed] = useState<boolean>(true);
  const [showOverdue, setShowOverdue] = useState<boolean>(true);
  const [sortBy, setSortBy] = useState<'start_time' | 'priority' | 'load' | 'tension'>('start_time');
  const [zoomLevel, setZoomLevel] = useState<number>(1);
  const [hoveredEvent, setHoveredEvent] = useState<string | null>(null);

  // Generate timeline data from simulation state
  const timelineData = useMemo(() => {
    const lanes: TimelineLane[] = [];
    const events: TimelineEvent[] = [];

    if (!simulationState?.obligation_states) return { lanes, events };

    const obligations = Object.values(simulationState.obligation_states);
    const currentStep = simulationState.current_step;

    // Group obligations by assigned roles
    const roleGroups: Record<string, any[]> = {};
    obligations.forEach((obligation: any) => {
      const roles = obligation.assigned_roles || [];
      roles.forEach(roleId => {
        if (!roleGroups[roleId]) {
          roleGroups[roleId] = [];
        }
        roleGroups[roleId].push(obligation);
      });
    });

    // Create lanes for each role
    Object.entries(roleGroups).forEach(([roleId, roleObligations], index) => {
      const lane: TimelineLane = {
        id: roleId,
        name: simulationState.role_states?.[roleId]?.name || `Role ${roleId}`,
        events: [],
        color: getRoleColor(index)
      };

      // Create events for each obligation
      roleObligations.forEach((obligation: any) => {
        const event: TimelineEvent = {
          id: `${obligation.obligation_id}_${roleId}`,
          obligationId: obligation.obligation_id,
          name: obligation.name || `Obligation ${obligation.obligation_id}`,
          startTime: 0, // Simplified - in real implementation, track creation time
          endTime: obligation.lifecycle_stage?.value === 'completed' ? currentStep : null,
          status: getObligationStatus(obligation, currentStep),
          load: obligation.base_load || obligation.load || 0,
          priority: obligation.priority_boost || 0,
          tensionGenerated: obligation.tension_generated || 0,
          assignedRoles: obligation.assigned_roles || [],
          color: getObligationColor(obligation, currentStep)
        };

        lane.events.push(event);
        events.push(event);
      });

      lanes.push(lane);
    });

    return { lanes, events };
  }, [simulationState]);

  // Sort lanes based on selected criteria
  const sortedLanes = useMemo(() => {
    return [...timelineData.lanes].sort((a, b) => {
      switch (sortBy) {
        case 'priority':
          const aPriority = Math.max(...a.events.map(e => e.priority));
          const bPriority = Math.max(...b.events.map(e => e.priority));
          return bPriority - aPriority;
        case 'load':
          const aLoad = Math.max(...a.events.map(e => e.load));
          const bLoad = Math.max(...b.events.map(e => e.load));
          return bLoad - aLoad;
        case 'tension':
          const aTension = Math.max(...a.events.map(e => e.tensionGenerated));
          const bTension = Math.max(...b.events.map(e => e.tensionGenerated));
          return bTension - aTension;
        default:
          return 0;
      }
    });
  }, [timelineData.lanes, sortBy]);

  // Draw timeline
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    // Clear canvas
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    const laneHeight = 40;
    const headerHeight = 60;
    const timeScale = (canvas.width - 200) / (timeRange.end - timeRange.start) * zoomLevel;

    // Draw background
    drawBackground(ctx, canvas.width, canvas.height, headerHeight, laneHeight, sortedLanes.length);

    // Draw time axis
    drawTimeAxis(ctx, timeRange, timeScale, headerHeight, canvas.width - 200);

    // Draw lanes and events
    if (viewMode === 'timeline') {
      drawTimelineView(ctx, sortedLanes, timeRange, timeScale, headerHeight, laneHeight, canvas.width);
    } else if (viewMode === 'gantt') {
      drawGanttView(ctx, sortedLanes, timeRange, timeScale, headerHeight, laneHeight, canvas.width);
    } else if (viewMode === 'load') {
      drawLoadView(ctx, sortedLanes, timeRange, timeScale, headerHeight, laneHeight, canvas.width);
    }

    // Draw current time indicator
    if (simulationState) {
      drawCurrentTimeIndicator(ctx, simulationState.current_step, timeRange, timeScale, headerHeight, laneHeight * sortedLanes.length);
    }

    // Draw UI overlays
    drawUIOverlay(ctx, simulationState);
  }, [sortedLanes, timeRange, viewMode, showCompleted, showFailed, showOverdue, zoomLevel, simulationState]);

  const drawBackground = (ctx: CanvasRenderingContext2D, width: number, height: number, headerHeight: number, laneHeight: number, laneCount: number) => {
    // Header background
    ctx.fillStyle = '#f8f9fa';
    ctx.fillRect(0, 0, width, headerHeight);

    // Lane backgrounds
    for (let i = 0; i < laneCount; i++) {
      ctx.fillStyle = i % 2 === 0 ? '#ffffff' : '#f8f9fa';
      ctx.fillRect(0, headerHeight + i * laneHeight, width, laneHeight);
    }

    // Grid lines
    ctx.strokeStyle = '#e9ecef';
    ctx.lineWidth = 1;

    // Vertical grid lines (time)
    const timeStep = Math.max(1, Math.floor((timeRange.end - timeRange.start) / 10));
    for (let t = timeRange.start; t <= timeRange.end; t += timeStep) {
      const x = 200 + (t - timeRange.start) * (width - 200) / (timeRange.end - timeRange.start) * zoomLevel;
      ctx.beginPath();
      ctx.moveTo(x, headerHeight);
      ctx.lineTo(x, height);
      ctx.stroke();
    }

    // Horizontal grid lines (lanes)
    for (let i = 0; i <= laneCount; i++) {
      const y = headerHeight + i * laneHeight;
      ctx.beginPath();
      ctx.moveTo(0, y);
      ctx.lineTo(width, y);
      ctx.stroke();
    }
  };

  const drawTimeAxis = (ctx: CanvasRenderingContext2D, timeRange: any, timeScale: number, headerHeight: number, plotWidth: number) => {
    ctx.fillStyle = '#495057';
    ctx.font = '12px Arial';
    ctx.textAlign = 'center';

    const timeStep = Math.max(1, Math.floor((timeRange.end - timeRange.start) / 10));
    for (let t = timeRange.start; t <= timeRange.end; t += timeStep) {
      const x = 200 + (t - timeRange.start) * timeScale;
      const y = headerHeight - 10;

      ctx.fillText(t.toString(), x, y);
    }
  };

  const drawTimelineView = (ctx: CanvasRenderingContext2D, lanes: TimelineLane[], timeRange: any, timeScale: number, headerHeight: number, laneHeight: number, canvasWidth: number) => {
    lanes.forEach((lane, laneIndex) => {
      const y = headerHeight + laneIndex * laneHeight + laneHeight / 2;

      // Draw lane label
      ctx.fillStyle = '#495057';
      ctx.font = '14px Arial';
      ctx.textAlign = 'left';
      ctx.fillText(lane.name, 10, y + 5);

      // Draw events
      lane.events.forEach(event => {
        if (!shouldShowEvent(event)) return;

        const startX = 200 + (event.startTime - timeRange.start) * timeScale;
        const endX = event.endTime ?
          200 + (event.endTime - timeRange.start) * timeScale :
          canvasWidth - 10;

        const width = Math.max(5, endX - startX);
        const height = laneHeight * 0.6;
        const x = startX;
        const eventY = y - height / 2;

        // Event background
        ctx.fillStyle = event.color;
        ctx.fillRect(x, eventY, width, height);

        // Event border
        ctx.strokeStyle = '#495057';
        ctx.lineWidth = 1;
        ctx.strokeRect(x, eventY, width, height);

        // Event label
        if (width > 50) {
          ctx.fillStyle = '#ffffff';
          ctx.font = '11px Arial';
          ctx.textAlign = 'center';
          const label = event.name.length > 10 ? event.name.substring(0, 10) + '...' : event.name;
          ctx.fillText(label, x + width / 2, eventY + height / 2 + 4);
        }

        // Status indicator
        drawStatusIndicator(ctx, event, x + width - 8, eventY + 4);
      });
    });
  };

  const drawGanttView = (ctx: CanvasRenderingContext2D, lanes: TimelineLane[], timeRange: any, timeScale: number, headerHeight: number, laneHeight: number, canvasWidth: number) => {
    // Gantt view shows dependencies and critical path
    lanes.forEach((lane, laneIndex) => {
      const y = headerHeight + laneIndex * laneHeight + laneHeight / 2;

      // Draw lane label
      ctx.fillStyle = '#495057';
      ctx.font = '14px Arial';
      ctx.textAlign = 'left';
      ctx.fillText(lane.name, 10, y + 5);

      // Draw events with dependencies
      lane.events.forEach((event, eventIndex) => {
        if (!shouldShowEvent(event)) return;

        const startX = 200 + (event.startTime - timeRange.start) * timeScale;
        const width = Math.max(20, event.load * 50); // Width based on load
        const height = laneHeight * 0.6;
        const x = startX;
        const eventY = y - height / 2;

        // Draw event bar
        ctx.fillStyle = event.color;
        ctx.fillRect(x, eventY, width, height);

        // Draw progress if completed
        if (event.endTime && event.status === 'completed') {
          ctx.fillStyle = 'rgba(255, 255, 255, 0.3)';
          ctx.fillRect(x, eventY, width, height);
        }

        // Draw dependencies (simplified)
        if (eventIndex > 0) {
          const prevEvent = lane.events[eventIndex - 1];
          const prevX = 200 + (prevEvent.startTime - timeRange.start) * timeScale + Math.max(20, prevEvent.load * 50);

          ctx.strokeStyle = '#6c757d';
          ctx.lineWidth = 1;
          ctx.setLineDash([5, 5]);
          ctx.beginPath();
          ctx.moveTo(prevX, y);
          ctx.lineTo(x, y);
          ctx.stroke();
          ctx.setLineDash([]);
        }
      });
    });
  };

  const drawLoadView = (ctx: CanvasRenderingContext2D, lanes: TimelineLane[], timeRange: any, timeScale: number, headerHeight: number, laneHeight: number, canvasWidth: number) => {
    // Load view shows obligation load over time
    lanes.forEach((lane, laneIndex) => {
      const y = headerHeight + laneIndex * laneHeight + laneHeight / 2;

      // Draw lane label
      ctx.fillStyle = '#495057';
      ctx.font = '14px Arial';
      ctx.textAlign = 'left';
      ctx.fillText(lane.name, 10, y + 5);

      // Draw load curve
      ctx.strokeStyle = lane.color;
      ctx.lineWidth = 2;
      ctx.beginPath();

      let hasPoints = false;
      for (let t = timeRange.start; t <= timeRange.end; t += 1) {
        const loadAtTime = calculateLoadAtTime(lane.events, t);
        if (loadAtTime > 0) {
          const x = 200 + (t - timeRange.start) * timeScale;
          const loadY = y - (loadAtTime * laneHeight * 0.3); // Scale load to fit lane height

          if (!hasPoints) {
            ctx.moveTo(x, loadY);
            hasPoints = true;
          } else {
            ctx.lineTo(x, loadY);
          }
        }
      }

      if (hasPoints) {
        ctx.stroke();
      }

      // Fill area under curve
      ctx.lineTo(200 + (timeRange.end - timeRange.start) * timeScale, y);
      ctx.lineTo(200, y);
      ctx.closePath();
      ctx.fillStyle = `${lane.color}33`; // Add transparency
      ctx.fill();
    });
  };

  const drawCurrentTimeIndicator = (ctx: CanvasRenderingContext2D, currentStep: number, timeRange: any, timeScale: number, headerHeight: number, totalHeight: number) => {
    const x = 200 + (currentStep - timeRange.start) * timeScale;

    if (x >= 200 && x <= 200 + (timeRange.end - timeRange.start) * timeScale) {
      ctx.strokeStyle = '#dc3545';
      ctx.lineWidth = 2;
      ctx.setLineDash([5, 5]);

      ctx.beginPath();
      ctx.moveTo(x, headerHeight);
      ctx.lineTo(x, headerHeight + totalHeight);
      ctx.stroke();

      ctx.setLineDash([]);

      // Current time label
      ctx.fillStyle = '#dc3545';
      ctx.font = '12px Arial';
      ctx.textAlign = 'center';
      ctx.fillText('NOW', x, headerHeight - 5);
    }
  };

  const drawUIOverlay = (ctx: CanvasRenderingContext2D, simulationState: SimulationState | null) => {
    const canvas = canvasRef.current!;
    ctx.fillStyle = '#333';
    ctx.font = '14px Arial';
    ctx.textAlign = 'left';

    if (simulationState) {
      ctx.fillText(`Step: ${simulationState.current_step}`, 10, canvas.height - 60);
      ctx.fillText(`Active Obligations: ${timelineData.events.filter(e => e.status === 'active').length}`, 10, canvas.height - 40);
      ctx.fillText(`Completed: ${timelineData.events.filter(e => e.status === 'completed').length}`, 10, canvas.height - 20);
    }
  };

  const drawStatusIndicator = (ctx: CanvasRenderingContext2D, event: TimelineEvent, x: number, y: number) => {
    let color = '#28a745'; // Default green for active
    let symbol = '●';

    switch (event.status) {
      case 'completed':
        color = '#28a745';
        symbol = '✓';
        break;
      case 'failed':
        color = '#dc3545';
        symbol = '✗';
        break;
      case 'overdue':
        color = '#ffc107';
        symbol = '⚠';
        break;
    }

    ctx.fillStyle = color;
    ctx.font = '12px Arial';
    ctx.textAlign = 'center';
    ctx.fillText(symbol, x, y);
  };

  // Helper functions
  const shouldShowEvent = (event: TimelineEvent): boolean => {
    switch (event.status) {
      case 'completed':
        return showCompleted;
      case 'failed':
        return showFailed;
      case 'overdue':
        return showOverdue;
      default:
        return true;
    }
  };

  const calculateLoadAtTime = (events: TimelineEvent[], time: number): number => {
    return events
      .filter(event => event.startTime <= time && (!event.endTime || event.endTime >= time))
      .reduce((total, event) => total + event.load, 0);
  };

  const getObligationStatus = (obligation: any, currentStep: number): 'active' | 'completed' | 'failed' | 'overdue' => {
    const stage = obligation.lifecycle_stage?.value || obligation.status || 'active';

    switch (stage) {
      case 'completed':
        return 'completed';
      case 'failed':
        return 'failed';
      default:
        // Check if overdue
        if (obligation.deadline && currentStep > obligation.deadline) {
          return 'overdue';
        }
        return 'active';
    }
  };

  const getObligationColor = (obligation: any, currentStep: number): string => {
    const status = getObligationStatus(obligation, currentStep);

    switch (status) {
      case 'completed':
        return '#28a745';
      case 'failed':
        return '#dc3545';
      case 'overdue':
        return '#ffc107';
      default:
        return '#007bff';
    }
  };

  const getRoleColor = (index: number): string => {
    const colors = ['#007bff', '#28a745', '#ffc107', '#dc3545', '#6f42c1', '#fd7e14', '#20c997', '#e83e8c'];
    return colors[index % colors.length];
  };

  // Mouse event handlers
  const handleMouseMove = (event: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const rect = canvas.getBoundingClientRect();
    const mouseX = event.clientX - rect.left;
    const mouseY = event.clientY - rect.top;

    // Check for hovering over events
    let hovered = null;
    const headerHeight = 60;
    const laneHeight = 40;

    sortedLanes.forEach((lane, laneIndex) => {
      const laneY = headerHeight + laneIndex * laneHeight;

      lane.events.forEach(event => {
        if (!shouldShowEvent(event)) return;

        const timeScale = (canvas.width - 200) / (timeRange.end - timeRange.start) * zoomLevel;
        const startX = 200 + (event.startTime - timeRange.start) * timeScale;
        const endX = event.endTime ?
          200 + (event.endTime - timeRange.start) * timeScale :
          canvas.width - 10;
        const eventY = laneY + laneHeight * 0.2;
        const eventHeight = laneHeight * 0.6;

        if (mouseX >= startX && mouseX <= endX && mouseY >= eventY && mouseY <= eventY + eventHeight) {
          hovered = event.id;
        }
      });
    });

    setHoveredEvent(hovered);
  };

  const handleMouseClick = (event: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const rect = canvas.getBoundingClientRect();
    const mouseX = event.clientX - rect.left;
    const mouseY = event.clientY - rect.top;

    // Find clicked event
    const headerHeight = 60;
    const laneHeight = 40;

    for (const lane of sortedLanes) {
      const laneIndex = sortedLanes.indexOf(lane);
      const laneY = headerHeight + laneIndex * laneHeight;

      for (const event of lane.events) {
        if (!shouldShowEvent(event)) continue;

        const timeScale = (canvas.width - 200) / (timeRange.end - timeRange.start) * zoomLevel;
        const startX = 200 + (event.startTime - timeRange.start) * timeScale;
        const endX = event.endTime ?
          200 + (event.endTime - timeRange.start) * timeScale :
          canvas.width - 10;
        const eventY = laneY + laneHeight * 0.2;
        const eventHeight = laneHeight * 0.6;

        if (mouseX >= startX && mouseX <= endX && mouseY >= eventY && mouseY <= eventY + eventHeight) {
          setSelectedEvent(event);
          return;
        }
      }
    }

    setSelectedEvent(null);
  };

  const handleWheel = (event: React.WheelEvent<HTMLCanvasElement>) => {
    event.preventDefault();
    const zoomFactor = event.deltaY > 0 ? 0.9 : 1.1;
    setZoomLevel(prev => Math.max(0.1, Math.min(3, prev * zoomFactor)));
  };

  // Statistics
  const timelineStats = useMemo(() => {
    const events = timelineData.events;
    const completed = events.filter(e => e.status === 'completed').length;
    const failed = events.filter(e => e.status === 'failed').length;
    const overdue = events.filter(e => e.status === 'overdue').length;
    const active = events.filter(e => e.status === 'active').length;

    const avgLoad = events.length > 0 ? events.reduce((sum, e) => sum + e.load, 0) / events.length : 0;
    const maxLoad = events.length > 0 ? Math.max(...events.map(e => e.load)) : 0;

    return {
      total: events.length,
      completed,
      failed,
      overdue,
      active,
      completionRate: events.length > 0 ? completed / events.length : 0,
      avgLoad: avgLoad.toFixed(2),
      maxLoad: maxLoad.toFixed(2)
    };
  }, [timelineData.events]);

  return (
    <div className="obligation-timeline">
      {/* Controls */}
      <div className="timeline-controls">
        <div className="control-group">
          <label>View Mode:</label>
          <select value={viewMode} onChange={(e) => setViewMode(e.target.value as any)}>
            <option value="timeline">Timeline</option>
            <option value="gantt">Gantt Chart</option>
            <option value="load">Load Curve</option>
          </select>
        </div>

        <div className="control-group">
          <label>Sort By:</label>
          <select value={sortBy} onChange={(e) => setSortBy(e.target.value as any)}>
            <option value="start_time">Start Time</option>
            <option value="priority">Priority</option>
            <option value="load">Load</option>
            <option value="tension">Tension</option>
          </select>
        </div>

        <div className="control-group">
          <label>
            <input
              type="checkbox"
              checked={showCompleted}
              onChange={(e) => setShowCompleted(e.target.checked)}
            />
            Show Completed
          </label>
        </div>

        <div className="control-group">
          <label>
            <input
              type="checkbox"
              checked={showFailed}
              onChange={(e) => setShowFailed(e.target.checked)}
            />
            Show Failed
          </label>
        </div>

        <div className="control-group">
          <label>
            <input
              type="checkbox"
              checked={showOverdue}
              onChange={(e) => setShowOverdue(e.target.checked)}
            />
            Show Overdue
          </label>
        </div>

        <div className="control-group">
          <label>Zoom:</label>
          <input
            type="range"
            min="0.1"
            max="3"
            step="0.1"
            value={zoomLevel}
            onChange={(e) => setZoomLevel(parseFloat(e.target.value))}
          />
          <span>{zoomLevel.toFixed(1)}x</span>
        </div>
      </div>

      {/* Main Canvas */}
      <div className="timeline-canvas-container">
        <canvas
          ref={canvasRef}
          width={800}
          height={400}
          onMouseMove={handleMouseMove}
          onClick={handleMouseClick}
          onWheel={handleWheel}
          className="timeline-canvas"
        />
      </div>

      {/* Statistics Panel */}
      {timelineStats && (
        <div className="timeline-stats">
          <h4>Obligation Timeline Statistics</h4>
          <div className="stats-grid">
            <div className="stat-item">
              <label>Total Obligations:</label>
              <span>{timelineStats.total}</span>
            </div>
            <div className="stat-item">
              <label>Completed:</label>
              <span className="success">{timelineStats.completed}</span>
            </div>
            <div className="stat-item">
              <label>Failed:</label>
              <span className="danger">{timelineStats.failed}</span>
            </div>
            <div className="stat-item">
              <label>Overdue:</label>
              <span className="warning">{timelineStats.overdue}</span>
            </div>
            <div className="stat-item">
              <label>Active:</label>
              <span className="info">{timelineStats.active}</span>
            </div>
            <div className="stat-item">
              <label>Completion Rate:</label>
              <span>{(parseFloat(timelineStats.completionRate) * 100).toFixed(1)}%</span>
            </div>
            <div className="stat-item">
              <label>Avg Load:</label>
              <span>{timelineStats.avgLoad}</span>
            </div>
            <div className="stat-item">
              <label>Max Load:</label>
              <span>{timelineStats.maxLoad}</span>
            </div>
          </div>
        </div>
      )}

      {/* Event Details Panel */}
      {selectedEvent && (
        <div className="event-details-panel">
          <h4>{selectedEvent.name}</h4>
          <div className="event-details">
            <div className="detail-item">
              <label>Status:</label>
              <span className={`status-${selectedEvent.status}`}>{selectedEvent.status.toUpperCase()}</span>
            </div>
            <div className="detail-item">
              <label>Load:</label>
              <span>{selectedEvent.load.toFixed(2)}</span>
            </div>
            <div className="detail-item">
              <label>Priority:</label>
              <span>{selectedEvent.priority.toFixed(2)}</span>
            </div>
            <div className="detail-item">
              <label>Tension Generated:</label>
              <span>{selectedEvent.tensionGenerated.toFixed(2)}</span>
            </div>
            <div className="detail-item">
              <label>Start Time:</label>
              <span>{selectedEvent.startTime}</span>
            </div>
            <div className="detail-item">
              <label>End Time:</label>
              <span>{selectedEvent.endTime || 'Ongoing'}</span>
            </div>
            <div className="detail-item">
              <label>Assigned Roles:</label>
              <span>{selectedEvent.assignedRoles.join(', ')}</span>
            </div>
          </div>
        </div>
      )}

      {/* Analytics Insights */}
      {analyticsData && analyticsData.results?.fulfillment_analytics && (
        <div className="analytics-insights">
          <h4>Fulfillment Analytics Insights</h4>
          <div className="insights-list">
            {analyticsData.results.fulfillment_analytics.overall_fulfillment_rate < 0.5 && (
              <div className="insight danger">
                ⚠️ Low overall fulfillment rate detected
              </div>
            )}
            {analyticsData.results.fulfillment_analytics.unfulfilled_obligations?.length > 0 && (
              <div className="insight warning">
                📋 {analyticsData.results.fulfillment_analytics.unfulfilled_obligations.length} unfulfilled obligations
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default ObligationTimeline;
