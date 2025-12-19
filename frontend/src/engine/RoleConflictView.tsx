import React, { useState, useEffect, useRef, useMemo } from 'react';
import './RoleConflictView.css';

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

interface RoleConflictViewProps {
  simulationState: SimulationState | null;
  analyticsData: AnalyticsData | null;
  onSimulationUpdate: (state: SimulationState) => void;
}

interface RoleNode {
  id: string;
  name: string;
  x: number;
  y: number;
  activation: number;
  load: number;
  priority: number;
  stability: number;
  conflicts: string[];
  color: string;
}

interface ConflictLink {
  source: string;
  target: string;
  strength: number;
  type: 'obligation_overlap' | 'priority_conflict' | 'resource_competition';
}

const RoleConflictView: React.FC<RoleConflictViewProps> = ({
  simulationState,
  analyticsData,
  onSimulationUpdate
}) => {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [selectedRole, setSelectedRole] = useState<string | null>(null);
  const [hoveredRole, setHoveredRole] = useState<string | null>(null);
  const [viewMode, setViewMode] = useState<'network' | 'hierarchy' | 'timeline'>('network');
  const [showLabels, setShowLabels] = useState<boolean>(true);
  const [showConflicts, setShowConflicts] = useState<boolean>(true);
  const [animationSpeed, setAnimationSpeed] = useState<number>(1);
  const [zoomLevel, setZoomLevel] = useState<number>(1);
  const [panOffset, setPanOffset] = useState<{ x: number; y: number }>({ x: 0, y: 0 });

  // Process role data from simulation state
  const roleNodes = useMemo(() => {
    if (!simulationState?.role_states) return [];

    return Object.entries(simulationState.role_states).map(([roleId, roleData], index) => {
      // Calculate position based on role relationships and conflicts
      const angle = (index / Object.keys(simulationState.role_states).length) * 2 * Math.PI;
      const radius = 150 + (roleData.activation_level || 0) * 50;

      return {
        id: roleId,
        name: roleData.name || `Role ${roleId}`,
        x: Math.cos(angle) * radius,
        y: Math.sin(angle) * radius,
        activation: roleData.activation_level || 0,
        load: roleData.current_load || 0,
        priority: roleData.current_priority || roleData.base_priority || 0,
        stability: roleData.stability_index || 1,
        conflicts: extractRoleConflicts(roleId, simulationState),
        color: getRoleColor(roleData)
      };
    });
  }, [simulationState]);

  // Process conflict links
  const conflictLinks = useMemo(() => {
    const links: ConflictLink[] = [];

    if (!simulationState?.active_conflicts) return links;

    // Extract conflicts from active conflicts
    simulationState.active_conflicts.forEach((conflict: any) => {
      if (conflict.involved_entities && conflict.involved_entities.length >= 2) {
        for (let i = 0; i < conflict.involved_entities.length - 1; i++) {
          for (let j = i + 1; j < conflict.involved_entities.length; j++) {
            const sourceId = conflict.involved_entities[i];
            const targetId = conflict.involved_entities[j];

            // Check if both entities are roles
            if (simulationState.role_states[sourceId] && simulationState.role_states[targetId]) {
              links.push({
                source: sourceId,
                target: targetId,
                strength: conflict.severity || 0.5,
                type: conflict.type || 'obligation_overlap'
              });
            }
          }
        }
      }
    });

    return links;
  }, [simulationState]);

  // Animation loop
  useEffect(() => {
    let animationId: number;

    const animate = () => {
      updateRolePositions();
      drawCanvas();
      animationId = requestAnimationFrame(animate);
    };

    if (simulationState?.status === 'running') {
      animationId = requestAnimationFrame(animate);
    } else {
      drawCanvas(); // Draw once if not running
    }

    return () => {
      if (animationId) {
        cancelAnimationFrame(animationId);
      }
    };
  }, [simulationState, roleNodes, conflictLinks, viewMode, showLabels, showConflicts, zoomLevel, panOffset]);

  const updateRolePositions = () => {
    // Apply force-directed layout for dynamic positioning
    roleNodes.forEach((node, i) => {
      // Repulsion from other nodes
      roleNodes.forEach((otherNode, j) => {
        if (i !== j) {
          const dx = node.x - otherNode.x;
          const dy = node.y - otherNode.y;
          const distance = Math.sqrt(dx * dx + dy * dy);

          if (distance > 0) {
            const force = 1000 / (distance * distance);
            const fx = (dx / distance) * force * 0.01;
            const fy = (dy / distance) * force * 0.01;

            node.x += fx * animationSpeed;
            node.y += fy * animationSpeed;
          }
        }
      });

      // Attraction to center
      const centerForce = 0.02;
      node.x -= node.x * centerForce * animationSpeed;
      node.y -= node.y * centerForce * animationSpeed;

      // Apply conflict-based forces
      conflictLinks.forEach(link => {
        if (link.source === node.id || link.target === node.id) {
          const otherId = link.source === node.id ? link.target : link.source;
          const otherNode = roleNodes.find(n => n.id === otherId);

          if (otherNode) {
            const dx = node.x - otherNode.x;
            const dy = node.y - otherNode.y;
            const distance = Math.sqrt(dx * dx + dy * dy);

            // Repulsion based on conflict strength
            const conflictForce = link.strength * 50;
            if (distance > 0) {
              const fx = (dx / distance) * conflictForce * 0.01;
              const fy = (dy / distance) * conflictForce * 0.01;

              node.x += fx * animationSpeed;
              node.y += fy * animationSpeed;
            }
          }
        }
      });
    });
  };

  const drawCanvas = () => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    // Clear canvas
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // Apply zoom and pan transformations
    ctx.save();
    ctx.translate(canvas.width / 2 + panOffset.x, canvas.height / 2 + panOffset.y);
    ctx.scale(zoomLevel, zoomLevel);

    // Draw conflict links first (behind nodes)
    if (showConflicts) {
      drawConflictLinks(ctx);
    }

    // Draw role nodes
    drawRoleNodes(ctx);

    // Draw labels
    if (showLabels) {
      drawLabels(ctx);
    }

    ctx.restore();

    // Draw UI overlays
    drawUIOverlay(ctx);
  };

  const drawConflictLinks = (ctx: CanvasRenderingContext2D) => {
    conflictLinks.forEach(link => {
      const sourceNode = roleNodes.find(n => n.id === link.source);
      const targetNode = roleNodes.find(n => n.id === link.target);

      if (sourceNode && targetNode) {
        ctx.strokeStyle = getConflictColor(link.type);
        ctx.lineWidth = link.strength * 3 + 1;
        ctx.globalAlpha = link.strength * 0.8 + 0.2;

        ctx.beginPath();
        ctx.moveTo(sourceNode.x, sourceNode.y);
        ctx.lineTo(targetNode.x, targetNode.y);
        ctx.stroke();

        // Draw conflict type indicator
        const midX = (sourceNode.x + targetNode.x) / 2;
        const midY = (sourceNode.y + targetNode.y) / 2;

        ctx.fillStyle = getConflictColor(link.type);
        ctx.globalAlpha = 1;
        ctx.beginPath();
        ctx.arc(midX, midY, 3, 0, 2 * Math.PI);
        ctx.fill();

        ctx.globalAlpha = 1;
      }
    });
  };

  const drawRoleNodes = (ctx: CanvasRenderingContext2D) => {
    roleNodes.forEach(node => {
      const radius = 20 + node.activation * 15;
      const isSelected = selectedRole === node.id;
      const isHovered = hoveredRole === node.id;

      // Draw node shadow
      ctx.shadowColor = 'rgba(0, 0, 0, 0.2)';
      ctx.shadowBlur = 5;
      ctx.shadowOffsetX = 2;
      ctx.shadowOffsetY = 2;

      // Draw main node
      ctx.fillStyle = node.color;
      ctx.globalAlpha = node.stability;

      ctx.beginPath();
      ctx.arc(node.x, node.y, radius, 0, 2 * Math.PI);
      ctx.fill();

      // Draw activation ring
      if (node.activation > 0.1) {
        ctx.strokeStyle = '#00ff00';
        ctx.lineWidth = 2;
        ctx.globalAlpha = node.activation;
        ctx.beginPath();
        ctx.arc(node.x, node.y, radius + 3, 0, 2 * Math.PI * node.activation);
        ctx.stroke();
      }

      // Draw selection/hover indicator
      if (isSelected || isHovered) {
        ctx.strokeStyle = isSelected ? '#ff0000' : '#ffff00';
        ctx.lineWidth = 3;
        ctx.globalAlpha = 1;
        ctx.beginPath();
        ctx.arc(node.x, node.y, radius + 5, 0, 2 * Math.PI);
        ctx.stroke();
      }

      // Reset shadow and alpha
      ctx.shadowBlur = 0;
      ctx.shadowOffsetX = 0;
      ctx.shadowOffsetY = 0;
      ctx.globalAlpha = 1;

      // Draw priority indicator
      if (node.priority > 0.5) {
        ctx.fillStyle = '#ffd700';
        ctx.beginPath();
        ctx.arc(node.x - radius + 5, node.y - radius + 5, 4, 0, 2 * Math.PI);
        ctx.fill();
      }

      // Draw load indicator
      if (node.load > 0.7) {
        ctx.fillStyle = '#ff6b6b';
        ctx.beginPath();
        ctx.arc(node.x + radius - 5, node.y - radius + 5, 4, 0, 2 * Math.PI);
        ctx.fill();
      }
    });
  };

  const drawLabels = (ctx: CanvasRenderingContext2D) => {
    ctx.fillStyle = '#333';
    ctx.font = '12px Arial';
    ctx.textAlign = 'center';

    roleNodes.forEach(node => {
      const isSelected = selectedRole === node.id;
      const isHovered = hoveredRole === node.id;

      if (isSelected || isHovered) {
        ctx.font = '14px Arial';
        ctx.fillStyle = '#000';
      } else {
        ctx.font = '12px Arial';
        ctx.fillStyle = '#666';
      }

      ctx.fillText(node.name, node.x, node.y + (20 + node.activation * 15) + 20);
    });
  };

  const drawUIOverlay = (ctx: CanvasRenderingContext2D) => {
    // Draw simulation info
    if (simulationState) {
      ctx.fillStyle = '#333';
      ctx.font = '14px Arial';
      ctx.textAlign = 'left';

      ctx.fillText(`Step: ${simulationState.current_step}`, 10, 30);
      ctx.fillText(`Tension: ${simulationState.total_tension.toFixed(2)}`, 10, 50);
      ctx.fillText(`Status: ${simulationState.status}`, 10, 70);
      ctx.fillText(`Roles: ${roleNodes.length}`, 10, 90);
      ctx.fillText(`Conflicts: ${conflictLinks.length}`, 10, 110);
    }

    // Draw legend
    drawLegend(ctx);
  };

  const drawLegend = (ctx: CanvasRenderingContext2D) => {
    const legendX = -canvasRef.current!.width / 2 + 20;
    const legendY = -canvasRef.current!.height / 2 + 20;

    ctx.fillStyle = '#f0f0f0';
    ctx.fillRect(legendX, legendY, 200, 150);

    ctx.strokeStyle = '#ccc';
    ctx.lineWidth = 1;
    ctx.strokeRect(legendX, legendY, 200, 150);

    ctx.fillStyle = '#333';
    ctx.font = '12px Arial';
    ctx.textAlign = 'left';

    let y = legendY + 20;
    ctx.fillText('Legend:', legendX + 10, y);
    y += 20;

    // Role colors
    ctx.fillText('Role Colors:', legendX + 10, y);
    y += 15;
    ctx.fillStyle = '#4CAF50';
    ctx.fillRect(legendX + 10, y - 10, 10, 10);
    ctx.fillStyle = '#333';
    ctx.fillText('Active', legendX + 25, y);

    y += 15;
    ctx.fillStyle = '#FFC107';
    ctx.fillRect(legendX + 10, y - 10, 10, 10);
    ctx.fillStyle = '#333';
    ctx.fillText('Moderate', legendX + 25, y);

    y += 15;
    ctx.fillStyle = '#F44336';
    ctx.fillRect(legendX + 10, y - 10, 10, 10);
    ctx.fillStyle = '#333';
    ctx.fillText('High Load', legendX + 25, y);

    // Conflict types
    y += 20;
    ctx.fillText('Conflicts:', legendX + 10, y);
    y += 15;
    ctx.strokeStyle = '#ff0000';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(legendX + 10, y);
    ctx.lineTo(legendX + 30, y);
    ctx.stroke();
    ctx.fillStyle = '#333';
    ctx.fillText('Obligation Overlap', legendX + 35, y);

    y += 15;
    ctx.strokeStyle = '#ff8800';
    ctx.beginPath();
    ctx.moveTo(legendX + 10, y);
    ctx.lineTo(legendX + 30, y);
    ctx.stroke();
    ctx.fillStyle = '#333';
    ctx.fillText('Priority Conflict', legendX + 35, y);
  };

  // Mouse event handlers
  const handleMouseMove = (event: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const rect = canvas.getBoundingClientRect();
    const mouseX = event.clientX - rect.left - canvas.width / 2 - panOffset.x;
    const mouseY = event.clientY - rect.top - canvas.height / 2 - panOffset.y;

    const scaledX = mouseX / zoomLevel;
    const scaledY = mouseY / zoomLevel;

    // Check for hovering over nodes
    let hovered = null;
    for (const node of roleNodes) {
      const distance = Math.sqrt((scaledX - node.x) ** 2 + (scaledY - node.y) ** 2);
      const radius = 20 + node.activation * 15;

      if (distance <= radius) {
        hovered = node.id;
        break;
      }
    }

    setHoveredRole(hovered);
  };

  const handleMouseClick = (event: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const rect = canvas.getBoundingClientRect();
    const mouseX = event.clientX - rect.left - canvas.width / 2 - panOffset.x;
    const mouseY = event.clientY - rect.top - canvas.height / 2 - panOffset.y;

    const scaledX = mouseX / zoomLevel;
    const scaledY = mouseY / zoomLevel;

    // Check for clicking on nodes
    let clicked = null;
    for (const node of roleNodes) {
      const distance = Math.sqrt((scaledX - node.x) ** 2 + (scaledY - node.y) ** 2);
      const radius = 20 + node.activation * 15;

      if (distance <= radius) {
        clicked = node.id;
        break;
      }
    }

    setSelectedRole(clicked === selectedRole ? null : clicked);
  };

  const handleWheel = (event: React.WheelEvent<HTMLCanvasElement>) => {
    event.preventDefault();
    const zoomFactor = event.deltaY > 0 ? 0.9 : 1.1;
    setZoomLevel(prev => Math.max(0.1, Math.min(3, prev * zoomFactor)));
  };

  // Utility functions
  function extractRoleConflicts(roleId: string, simulationState: SimulationState): string[] {
    const conflicts: string[] = [];

    if (simulationState.active_conflicts) {
      simulationState.active_conflicts.forEach((conflict: any) => {
        if (conflict.involved_entities && conflict.involved_entities.includes(roleId)) {
          conflict.involved_entities.forEach((entityId: string) => {
            if (entityId !== roleId && simulationState.role_states[entityId]) {
              conflicts.push(entityId);
            }
          });
        }
      });
    }

    return [...new Set(conflicts)]; // Remove duplicates
  }

  function getRoleColor(roleData: any): string {
    const activation = roleData.activation_level || 0;
    const load = roleData.current_load || 0;
    const stability = roleData.stability_index || 1;

    if (load > 0.8) return '#F44336'; // High load - red
    if (activation > 0.7) return '#4CAF50'; // High activation - green
    if (stability < 0.5) return '#FFC107'; // Low stability - yellow
    return '#2196F3'; // Default - blue
  }

  function getConflictColor(conflictType: string): string {
    switch (conflictType) {
      case 'obligation_overlap': return '#ff0000';
      case 'priority_conflict': return '#ff8800';
      case 'resource_competition': return '#ff0088';
      default: return '#888888';
    }
  }

  const selectedRoleData = selectedRole ? roleNodes.find(n => n.id === selectedRole) : null;

  return (
    <div className="role-conflict-view">
      {/* Controls */}
      <div className="view-controls">
        <div className="control-group">
          <label>View Mode:</label>
          <select value={viewMode} onChange={(e) => setViewMode(e.target.value as any)}>
            <option value="network">Network</option>
            <option value="hierarchy">Hierarchy</option>
            <option value="timeline">Timeline</option>
          </select>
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
          <label>
            <input
              type="checkbox"
              checked={showConflicts}
              onChange={(e) => setShowConflicts(e.target.checked)}
            />
            Show Conflicts
          </label>
        </div>

        <div className="control-group">
          <label>Animation Speed:</label>
          <input
            type="range"
            min="0"
            max="2"
            step="0.1"
            value={animationSpeed}
            onChange={(e) => setAnimationSpeed(parseFloat(e.target.value))}
          />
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
      <div className="canvas-container">
        <canvas
          ref={canvasRef}
          width={800}
          height={600}
          onMouseMove={handleMouseMove}
          onClick={handleMouseClick}
          onWheel={handleWheel}
          className="conflict-canvas"
        />
      </div>

      {/* Role Details Panel */}
      {selectedRoleData && (
        <div className="role-details-panel">
          <h3>{selectedRoleData.name}</h3>
          <div className="role-metrics">
            <div className="metric">
              <label>Activation:</label>
              <span>{(selectedRoleData.activation * 100).toFixed(1)}%</span>
            </div>
            <div className="metric">
              <label>Load:</label>
              <span>{(selectedRoleData.load * 100).toFixed(1)}%</span>
            </div>
            <div className="metric">
              <label>Priority:</label>
              <span>{(selectedRoleData.priority * 100).toFixed(1)}%</span>
            </div>
            <div className="metric">
              <label>Stability:</label>
              <span>{(selectedRoleData.stability * 100).toFixed(1)}%</span>
            </div>
          </div>

          {selectedRoleData.conflicts.length > 0 && (
            <div className="role-conflicts">
              <h4>Conflicts:</h4>
              <ul>
                {selectedRoleData.conflicts.map(conflictId => {
                  const conflictRole = roleNodes.find(n => n.id === conflictId);
                  return (
                    <li key={conflictId}>
                      {conflictRole?.name || `Role ${conflictId}`}
                    </li>
                  );
                })}
              </ul>
            </div>
          )}
        </div>
      )}

      {/* Analytics Summary */}
      {analyticsData && (
        <div className="analytics-summary">
          <h4>Analytics Summary</h4>
          <div className="analytics-metrics">
            <div className="metric">
              <label>System Health:</label>
              <span>{analyticsData.results?.system_insights?.system_health_score ?
                (analyticsData.results.system_insights.system_health_score * 100).toFixed(1) : 'N/A'}%</span>
            </div>
            <div className="metric">
              <label>Active Conflicts:</label>
              <span>{conflictLinks.length}</span>
            </div>
            <div className="metric">
              <label>Role Stability:</label>
              <span>{analyticsData.results?.stability_analytics?.average_stability ?
                (analyticsData.results.stability_analytics.average_stability * 100).toFixed(1) : 'N/A'}%</span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default RoleConflictView;
