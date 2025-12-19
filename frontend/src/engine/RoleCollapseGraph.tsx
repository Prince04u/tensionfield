import React, { useState, useEffect, useRef, useMemo } from 'react';
import './RoleCollapseGraph.css';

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

interface RoleCollapseGraphProps {
  simulationState: SimulationState | null;
  analyticsData: AnalyticsData | null;
  onSimulationUpdate: (state: SimulationState) => void;
}

interface RoleNode {
  id: string;
  name: string;
  x: number;
  y: number;
  stability: number;
  tension: number;
  obligations: number;
  status: 'stable' | 'stressed' | 'collapsing' | 'collapsed';
  connections: string[];
  color: string;
  size: number;
}

interface CollapseEvent {
  id: string;
  roleId: string;
  timestamp: number;
  severity: 'minor' | 'major' | 'critical';
  trigger: string;
  cascade: string[];
}

const RoleCollapseGraph: React.FC<RoleCollapseGraphProps> = ({
  simulationState,
  analyticsData,
  onSimulationUpdate
}) => {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [selectedNode, setSelectedNode] = useState<RoleNode | null>(null);
  const [viewMode, setViewMode] = useState<'network' | 'cascade' | 'timeline'>('network');
  const [showConnections, setShowConnections] = useState<boolean>(true);
  const [showLabels, setShowLabels] = useState<boolean>(true);
  const [clusterBy, setClusterBy] = useState<'stability' | 'tension' | 'status'>('stability');
  const [forceStrength, setForceStrength] = useState<number>(1);
  const [animationSpeed, setAnimationSpeed] = useState<number>(1);
  const [draggedNode, setDraggedNode] = useState<string | null>(null);

  // Generate role nodes from simulation state
  const roleNodes = useMemo(() => {
    const nodes: RoleNode[] = [];

    if (!simulationState?.role_states) return nodes;

    const roles = Object.values(simulationState.role_states);
    const canvas = canvasRef.current;
    const width = canvas?.width || 800;
    const height = canvas?.height || 600;

    roles.forEach((role: any, index: number) => {
      // Calculate role stability and status
      const tension = role.current_load || 0;
      const obligations = role.obligations?.length || 0;
      const baseStability = role.stability || 1.0;

      // Apply tension degradation
      const stability = Math.max(0, baseStability - tension * 0.1 - obligations * 0.05);

      let status: 'stable' | 'stressed' | 'collapsing' | 'collapsed' = 'stable';
      if (stability < 0.3) status = 'collapsed';
      else if (stability < 0.5) status = 'collapsing';
      else if (stability < 0.7) status = 'stressed';

      // Position nodes based on clustering
      let x, y;
      if (clusterBy === 'stability') {
        x = (1 - stability) * width * 0.8 + width * 0.1;
        y = (index / roles.length) * height;
      } else if (clusterBy === 'tension') {
        x = (tension / 2) * width * 0.8 + width * 0.1; // Assume max tension of 2
        y = (index / roles.length) * height;
      } else { // status
        const statusOrder = { stable: 0, stressed: 1, collapsing: 2, collapsed: 3 };
        x = (statusOrder[status] / 3) * width * 0.8 + width * 0.1;
        y = (index / roles.length) * height;
      }

      // Add some randomness to prevent perfect alignment
      x += (Math.random() - 0.5) * 50;
      y += (Math.random() - 0.5) * 50;

      const node: RoleNode = {
        id: role.role_id || `role_${index}`,
        name: role.name || `Role ${index + 1}`,
        x,
        y,
        stability,
        tension,
        obligations,
        status,
        connections: role.connections || [],
        color: getStatusColor(status),
        size: 20 + stability * 20 // Size based on stability
      };

      nodes.push(node);
    });

    // Apply force-directed layout if enabled
    if (forceStrength > 0) {
      applyForceLayout(nodes, width, height, forceStrength);
    }

    return nodes;
  }, [simulationState, clusterBy, forceStrength]);

  // Generate collapse events
  const collapseEvents = useMemo(() => {
    const events: CollapseEvent[] = [];

    roleNodes.forEach(node => {
      if (node.status === 'collapsing' || node.status === 'collapsed') {
        const severity: 'minor' | 'major' | 'critical' =
          node.stability < 0.2 ? 'critical' :
          node.stability < 0.4 ? 'major' : 'minor';

        events.push({
          id: `collapse_${node.id}_${simulationState?.current_step || 0}`,
          roleId: node.id,
          timestamp: simulationState?.current_step || 0,
          severity,
          trigger: node.tension > 1.5 ? 'High Tension' :
                   node.obligations > 5 ? 'Overload' : 'Stability Loss',
          cascade: node.connections.filter(conn => {
            const connectedNode = roleNodes.find(n => n.id === conn);
            return connectedNode && connectedNode.stability < 0.5;
          })
        });
      }
    });

    return events;
  }, [roleNodes, simulationState]);

  // Apply force-directed layout
  const applyForceLayout = (nodes: RoleNode[], width: number, height: number, strength: number) => {
    const iterations = 50;
    const repulsionStrength = 500 * strength;
    const attractionStrength = 0.01 * strength;

    for (let iter = 0; iter < iterations; iter++) {
      // Calculate repulsive forces
      nodes.forEach(node => {
        node.x = Math.max(20, Math.min(width - 20, node.x));
        node.y = Math.max(20, Math.min(height - 20, node.y));
      });

      nodes.forEach((nodeA, i) => {
        nodes.forEach((nodeB, j) => {
          if (i >= j) return;

          const dx = nodeB.x - nodeA.x;
          const dy = nodeB.y - nodeA.y;
          const distance = Math.sqrt(dx * dx + dy * dy);

          if (distance === 0) return;

          const force = repulsionStrength / (distance * distance);
          const fx = (dx / distance) * force;
          const fy = (dy / distance) * force;

          nodeA.x -= fx * 0.01;
          nodeA.y -= fy * 0.01;
          nodeB.x += fx * 0.01;
          nodeB.y += fy * 0.01;
        });
      });

      // Calculate attractive forces for connections
      nodes.forEach(node => {
        node.connections.forEach(connId => {
          const connectedNode = nodes.find(n => n.id === connId);
          if (!connectedNode) return;

          const dx = connectedNode.x - node.x;
          const dy = connectedNode.y - node.y;
          const distance = Math.sqrt(dx * dx + dy * dy);

          const force = distance * attractionStrength;
          const fx = (dx / distance) * force;
          const fy = (dy / distance) * force;

          node.x += fx * 0.01;
          connectedNode.x -= fx * 0.01;
          node.y += fy * 0.01;
          connectedNode.y -= fy * 0.01;
        });
      });
    }
  };

  // Draw graph
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    // Clear canvas
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    if (viewMode === 'network') {
      drawNetworkView(ctx, canvas.width, canvas.height);
    } else if (viewMode === 'cascade') {
      drawCascadeView(ctx, canvas.width, canvas.height);
    } else if (viewMode === 'timeline') {
      drawTimelineView(ctx, canvas.width, canvas.height);
    }

    // Draw UI overlays
    drawUIOverlay(ctx);
  }, [viewMode, roleNodes, showConnections, showLabels, collapseEvents]);

  const drawNetworkView = (ctx: CanvasRenderingContext2D, width: number, height: number) => {
    // Draw connections first (behind nodes)
    if (showConnections) {
      ctx.strokeStyle = '#e9ecef';
      ctx.lineWidth = 2;

      roleNodes.forEach(node => {
        node.connections.forEach(connId => {
          const connectedNode = roleNodes.find(n => n.id === connId);
          if (!connectedNode) return;

          // Connection strength based on stability correlation
          const strength = (node.stability + connectedNode.stability) / 2;
          ctx.strokeStyle = strength > 0.7 ? '#28a745' : strength > 0.4 ? '#ffc107' : '#dc3545';

          ctx.beginPath();
          ctx.moveTo(node.x, node.y);
          ctx.lineTo(connectedNode.x, connectedNode.y);
          ctx.stroke();

          // Draw arrow if one node is collapsing
          if (node.status === 'collapsing' || connectedNode.status === 'collapsing') {
            drawArrow(ctx, node.x, node.y, connectedNode.x, connectedNode.y);
          }
        });
      });
    }

    // Draw nodes
    roleNodes.forEach(node => {
      // Node shadow
      ctx.fillStyle = 'rgba(0, 0, 0, 0.2)';
      ctx.beginPath();
      ctx.arc(node.x + 2, node.y + 2, node.size, 0, 2 * Math.PI);
      ctx.fill();

      // Node body
      ctx.fillStyle = node.color;
      ctx.beginPath();
      ctx.arc(node.x, node.y, node.size, 0, 2 * Math.PI);
      ctx.fill();

      // Node border
      ctx.strokeStyle = '#ffffff';
      ctx.lineWidth = 2;
      ctx.stroke();

      // Status indicator ring
      if (node.status !== 'stable') {
        ctx.strokeStyle = getStatusRingColor(node.status);
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.arc(node.x, node.y, node.size + 5, 0, 2 * Math.PI);
        ctx.stroke();
      }

      // Node label
      if (showLabels) {
        ctx.fillStyle = '#ffffff';
        ctx.font = '12px Arial';
        ctx.textAlign = 'center';
        ctx.fillText(node.name, node.x, node.y + node.size + 15);
      }

      // Stability indicator
      drawStabilityIndicator(ctx, node);
    });
  };

  const drawCascadeView = (ctx: CanvasRenderingContext2D, width: number, height: number) => {
    const sortedNodes = [...roleNodes].sort((a, b) => a.stability - b.stability);
    const nodeSpacing = width / (sortedNodes.length + 1);

    sortedNodes.forEach((node, index) => {
      const x = (index + 1) * nodeSpacing;
      const baseY = height / 2;
      const cascadeOffset = (1 - node.stability) * 100; // Cascade effect

      const y = baseY + cascadeOffset;

      // Draw cascade connections
      if (index > 0) {
        const prevNode = sortedNodes[index - 1];
        const prevX = (index) * nodeSpacing;
        const prevY = baseY + (1 - prevNode.stability) * 100;

        ctx.strokeStyle = '#dc3545';
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.moveTo(prevX, prevY);
        ctx.lineTo(x, y);
        ctx.stroke();

        // Cascade arrow
        drawArrow(ctx, prevX, prevY, x, y);
      }

      // Draw node
      ctx.fillStyle = node.color;
      ctx.beginPath();
      ctx.arc(x, y, node.size, 0, 2 * Math.PI);
      ctx.fill();

      // Status text
      ctx.fillStyle = '#ffffff';
      ctx.font = '10px Arial';
      ctx.textAlign = 'center';
      ctx.fillText(node.status.toUpperCase(), x, y + 3);

      if (showLabels) {
        ctx.fillStyle = '#495057';
        ctx.font = '12px Arial';
        ctx.fillText(node.name, x, y + node.size + 15);
      }
    });

    // Draw collapse timeline
    drawCollapseTimeline(ctx, width, height, sortedNodes);
  };

  const drawTimelineView = (ctx: CanvasRenderingContext2D, width: number, height: number) => {
    const margin = 60;
    const plotWidth = width - 2 * margin;
    const plotHeight = height - 2 * margin;

    // Draw axes
    ctx.strokeStyle = '#495057';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(margin, margin);
    ctx.lineTo(margin, height - margin);
    ctx.lineTo(width - margin, height - margin);
    ctx.stroke();

    // Draw collapse events over time
    collapseEvents.forEach(event => {
      const x = margin + (event.timestamp / 100) * plotWidth; // Assuming max 100 steps
      const y = height - margin - (event.severity === 'critical' ? 100 :
                                   event.severity === 'major' ? 60 : 20);

      // Event marker
      ctx.fillStyle = getSeverityColor(event.severity);
      ctx.beginPath();
      ctx.arc(x, y, 6, 0, 2 * Math.PI);
      ctx.fill();

      // Event label
      ctx.fillStyle = '#495057';
      ctx.font = '10px Arial';
      ctx.textAlign = 'center';
      ctx.fillText(event.trigger, x, y - 10);

      // Cascade lines
      if (event.cascade.length > 0) {
        ctx.strokeStyle = '#dc3545';
        ctx.lineWidth = 1;
        ctx.setLineDash([5, 5]);

        event.cascade.forEach(cascadeId => {
          const cascadeNode = roleNodes.find(n => n.id === cascadeId);
          if (cascadeNode) {
            ctx.beginPath();
            ctx.moveTo(x, y);
            ctx.lineTo(x + 50, y + 30);
            ctx.stroke();
          }
        });

        ctx.setLineDash([]);
      }
    });
  };

  const drawArrow = (ctx: CanvasRenderingContext2D, fromX: number, fromY: number, toX: number, toY: number) => {
    const headLength = 10;
    const angle = Math.atan2(toY - fromY, toX - fromX);

    ctx.beginPath();
    ctx.moveTo(toX, toY);
    ctx.lineTo(toX - headLength * Math.cos(angle - Math.PI / 6), toY - headLength * Math.sin(angle - Math.PI / 6));
    ctx.moveTo(toX, toY);
    ctx.lineTo(toX - headLength * Math.cos(angle + Math.PI / 6), toY - headLength * Math.sin(angle + Math.PI / 6));
    ctx.stroke();
  };

  const drawStabilityIndicator = (ctx: CanvasRenderingContext2D, node: RoleNode) => {
    // Stability bar
    const barWidth = node.size * 2;
    const barHeight = 4;
    const barX = node.x - barWidth / 2;
    const barY = node.y - node.size - 10;

    // Background
    ctx.fillStyle = '#e9ecef';
    ctx.fillRect(barX, barY, barWidth, barHeight);

    // Fill
    ctx.fillStyle = node.color;
    ctx.fillRect(barX, barY, barWidth * node.stability, barHeight);

    // Border
    ctx.strokeStyle = '#495057';
    ctx.lineWidth = 1;
    ctx.strokeRect(barX, barY, barWidth, barHeight);
  };

  const drawCollapseTimeline = (ctx: CanvasRenderingContext2D, width: number, height: number, sortedNodes: RoleNode[]) => {
    const timelineY = height - 50;
    const timelineWidth = width - 100;

    // Timeline bar
    ctx.strokeStyle = '#495057';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(50, timelineY);
    ctx.lineTo(50 + timelineWidth, timelineY);
    ctx.stroke();

    // Timeline labels
    ctx.fillStyle = '#6c757d';
    ctx.font = '10px Arial';
    ctx.textAlign = 'center';
    ctx.fillText('Stability → Collapse', width / 2, timelineY + 20);

    // Stability markers
    ['Stable', 'Stressed', 'Collapsing', 'Collapsed'].forEach((label, index) => {
      const x = 50 + (index / 3) * timelineWidth;
      ctx.fillText(label, x, timelineY - 10);
    });
  };

  const drawUIOverlay = (ctx: CanvasRenderingContext2D) => {
    const canvas = canvasRef.current!;
    ctx.fillStyle = '#333';
    ctx.font = '14px Arial';
    ctx.textAlign = 'left';

    if (simulationState) {
      ctx.fillText(`Step: ${simulationState.current_step}`, 10, 30);
      ctx.fillText(`Collapsing Roles: ${roleNodes.filter(n => n.status === 'collapsing').length}`, 10, 50);
      ctx.fillText(`Collapsed Roles: ${roleNodes.filter(n => n.status === 'collapsed').length}`, 10, 70);
    }
  };

  // Helper functions
  const getStatusColor = (status: string): string => {
    switch (status) {
      case 'stable': return '#28a745';
      case 'stressed': return '#ffc107';
      case 'collapsing': return '#fd7e14';
      case 'collapsed': return '#dc3545';
      default: return '#6c757d';
    }
  };

  const getStatusRingColor = (status: string): string => {
    switch (status) {
      case 'stressed': return '#ffc107';
      case 'collapsing': return '#fd7e14';
      case 'collapsed': return '#dc3545';
      default: return '#28a745';
    }
  };

  const getSeverityColor = (severity: string): string => {
    switch (severity) {
      case 'minor': return '#ffc107';
      case 'major': return '#fd7e14';
      case 'critical': return '#dc3545';
      default: return '#6c757d';
    }
  };

  // Mouse event handlers
  const handleMouseDown = (event: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const rect = canvas.getBoundingClientRect();
    const mouseX = event.clientX - rect.left;
    const mouseY = event.clientY - rect.top;

    // Check if clicking on a node
    const clickedNode = roleNodes.find(node => {
      const distance = Math.sqrt((mouseX - node.x) ** 2 + (mouseY - node.y) ** 2);
      return distance <= node.size;
    });

    if (clickedNode) {
      setDraggedNode(clickedNode.id);
    }
  };

  const handleMouseMove = (event: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const rect = canvas.getBoundingClientRect();
    const mouseX = event.clientX - rect.left;
    const mouseY = event.clientY - rect.top;

    // Handle dragging
    if (draggedNode) {
      // Update node position (this would need state management for persistence)
      const node = roleNodes.find(n => n.id === draggedNode);
      if (node) {
        node.x = mouseX;
        node.y = mouseY;
        // Trigger re-render
        setDraggedNode(draggedNode); // Force re-render
      }
      return;
    }

    // Check for hovering
    const hoveredNode = roleNodes.find(node => {
      const distance = Math.sqrt((mouseX - node.x) ** 2 + (mouseY - node.y) ** 2);
      return distance <= node.size;
    });

    setSelectedNode(hoveredNode || null);
  };

  const handleMouseUp = () => {
    setDraggedNode(null);
  };

  // Statistics
  const graphStats = useMemo(() => {
    const total = roleNodes.length;
    const stable = roleNodes.filter(n => n.status === 'stable').length;
    const stressed = roleNodes.filter(n => n.status === 'stressed').length;
    const collapsing = roleNodes.filter(n => n.status === 'collapsing').length;
    const collapsed = roleNodes.filter(n => n.status === 'collapsed').length;

    const avgStability = roleNodes.length > 0 ?
      roleNodes.reduce((sum, node) => sum + node.stability, 0) / roleNodes.length : 0;

    const totalConnections = roleNodes.reduce((sum, node) => sum + node.connections.length, 0) / 2; // Divide by 2 since connections are bidirectional

    return {
      total,
      stable,
      stressed,
      collapsing,
      collapsed,
      avgStability: (avgStability * 100).toFixed(1),
      totalConnections,
      collapseRate: total > 0 ? ((collapsing + collapsed) / total * 100).toFixed(1) : '0'
    };
  }, [roleNodes]);

  return (
    <div className="role-collapse-graph">
      {/* Controls */}
      <div className="graph-controls">
        <div className="control-group">
          <label>View Mode:</label>
          <select value={viewMode} onChange={(e) => setViewMode(e.target.value as any)}>
            <option value="network">Network Graph</option>
            <option value="cascade">Cascade View</option>
            <option value="timeline">Timeline</option>
          </select>
        </div>

        <div className="control-group">
          <label>Cluster By:</label>
          <select value={clusterBy} onChange={(e) => setClusterBy(e.target.value as any)}>
            <option value="stability">Stability</option>
            <option value="tension">Tension</option>
            <option value="status">Status</option>
          </select>
        </div>

        <div className="control-group">
          <label>
            <input
              type="checkbox"
              checked={showConnections}
              onChange={(e) => setShowConnections(e.target.checked)}
            />
            Show Connections
          </label>
        </div>

        <div className="control-group">
          <label>
            <input
              type="checkbox"
              checked={showLabels}
              onChange={(e) => setShowLabels(e.target.checked)}
            />
            Show Labels
          </label>
        </div>

        <div className="control-group">
          <label>Force Strength:</label>
          <input
            type="range"
            min="0"
            max="2"
            step="0.1"
            value={forceStrength}
            onChange={(e) => setForceStrength(parseFloat(e.target.value))}
          />
          <span>{forceStrength.toFixed(1)}</span>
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
      <div className="graph-canvas-container">
        <canvas
          ref={canvasRef}
          width={800}
          height={500}
          onMouseDown={handleMouseDown}
          onMouseMove={handleMouseMove}
          onMouseUp={handleMouseUp}
          onMouseLeave={handleMouseUp}
          className="graph-canvas"
        />
      </div>

      {/* Statistics Panel */}
      {graphStats && (
        <div className="graph-stats">
          <h4>Role Collapse Statistics</h4>
          <div className="stats-grid">
            <div className="stat-item">
              <label>Total Roles:</label>
              <span>{graphStats.total}</span>
            </div>
            <div className="stat-item">
              <label>Stable:</label>
              <span className="status-stable">{graphStats.stable}</span>
            </div>
            <div className="stat-item">
              <label>Stressed:</label>
              <span className="status-stressed">{graphStats.stressed}</span>
            </div>
            <div className="stat-item">
              <label>Collapsing:</label>
              <span className="status-collapsing">{graphStats.collapsing}</span>
            </div>
            <div className="stat-item">
              <label>Collapsed:</label>
              <span className="status-collapsed">{graphStats.collapsed}</span>
            </div>
            <div className="stat-item">
              <label>Avg Stability:</label>
              <span>{graphStats.avgStability}%</span>
            </div>
            <div className="stat-item">
              <label>Connections:</label>
              <span>{graphStats.totalConnections}</span>
            </div>
            <div className="stat-item">
              <label>Collapse Rate:</label>
              <span>{graphStats.collapseRate}%</span>
            </div>
          </div>
        </div>
      )}

      {/* Node Details Panel */}
      {selectedNode && (
        <div className="node-details-panel">
          <h4>{selectedNode.name}</h4>
          <div className="node-details">
            <div className="detail-item">
              <label>Status:</label>
              <span className={`status-${selectedNode.status}`}>
                {selectedNode.status.toUpperCase()}
              </span>
            </div>
            <div className="detail-item">
              <label>Stability:</label>
              <span>{(selectedNode.stability * 100).toFixed(1)}%</span>
            </div>
            <div className="detail-item">
              <label>Tension:</label>
              <span>{selectedNode.tension.toFixed(2)}</span>
            </div>
            <div className="detail-item">
              <label>Obligations:</label>
              <span>{selectedNode.obligations}</span>
            </div>
            <div className="detail-item">
              <label>Connections:</label>
              <span>{selectedNode.connections.length}</span>
            </div>
          </div>
        </div>
      )}

      {/* Collapse Events Panel */}
      {collapseEvents.length > 0 && (
        <div className="collapse-events-panel">
          <h4>Recent Collapse Events</h4>
          <div className="events-list">
            {collapseEvents.slice(0, 5).map(event => (
              <div key={event.id} className={`event-item severity-${event.severity}`}>
                <div className="event-header">
                  <span className="event-role">{roleNodes.find(n => n.id === event.roleId)?.name}</span>
                  <span className="event-severity">{event.severity.toUpperCase()}</span>
                </div>
                <div className="event-details">
                  <span>Trigger: {event.trigger}</span>
                  <span>Cascade: {event.cascade.length} roles</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Analytics Insights */}
      {analyticsData && analyticsData.results?.role_stability && (
        <div className="analytics-insights">
          <h4>Role Stability Analytics Insights</h4>
          <div className="insights-list">
            {analyticsData.results.role_stability.collapse_risk > 0.8 && (
              <div className="insight danger">
                🚨 High collapse risk detected across roles
              </div>
            )}
            {analyticsData.results.role_stability.stability_trends?.declining && (
              <div className="insight warning">
                📉 Role stability trending downward
              </div>
            )}
            {analyticsData.results.role_stability.abandonment_predictions?.length > 0 && (
              <div className="insight info">
                🎯 {analyticsData.results.role_stability.abandonment_predictions.length} roles at risk of abandonment
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default RoleCollapseGraph;
