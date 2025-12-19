import React, { useState, useEffect, useRef, useMemo } from 'react';
import './TensionHeatmap.css';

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

interface TensionHeatmapProps {
  simulationState: SimulationState | null;
  analyticsData: AnalyticsData | null;
  onSimulationUpdate: (state: SimulationState) => void;
}

interface HeatmapData {
  x: number;
  y: number;
  value: number;
  intensity: number;
  timestamp: number;
}

const TensionHeatmap: React.FC<TensionHeatmapProps> = ({
  simulationState,
  analyticsData,
  onSimulationUpdate
}) => {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [selectedPoint, setSelectedPoint] = useState<{x: number, y: number, value: number} | null>(null);
  const [viewMode, setViewMode] = useState<'2d' | '3d' | 'contour'>('2d');
  const [timeRange, setTimeRange] = useState<'all' | 'recent' | 'custom'>('all');
  const [colorScheme, setColorScheme] = useState<'viridis' | 'plasma' | 'inferno' | 'magma'>('viridis');
  const [showLegend, setShowLegend] = useState<boolean>(true);
  const [interpolation, setInterpolation] = useState<'nearest' | 'linear' | 'cubic'>('linear');
  const [zoomLevel, setZoomLevel] = useState<number>(1);
  const [panOffset, setPanOffset] = useState<{ x: number; y: number }>({ x: 0, y: 0 });

  // Generate heatmap data from simulation state
  const heatmapData = useMemo(() => {
    const data: HeatmapData[] = [];

    if (!simulationState?.role_states) return data;

    const roles = Object.values(simulationState.role_states);
    const obligations = Object.values(simulationState.obligation_states || {});

    // Create tension distribution grid
    const gridSize = 20;
    const step = simulationState.current_step;

    for (let x = 0; x < gridSize; x++) {
      for (let y = 0; y < gridSize; y++) {
        // Calculate tension at this grid point
        let totalTension = 0;
        let roleContributions = 0;
        let obligationContributions = 0;

        // Role-based tension
        roles.forEach((role: any, roleIndex: number) => {
          const roleX = (roleIndex % 5) * 4; // Distribute roles across grid
          const roleY = Math.floor(roleIndex / 5) * 4;

          const distance = Math.sqrt((x - roleX) ** 2 + (y - roleY) ** 2);
          const influence = Math.max(0, 1 - distance / 8); // Influence radius of 8

          const roleTension = (role.activation_level || 0) * (role.current_load || 0) * influence;
          totalTension += roleTension;
          if (influence > 0.1) roleContributions++;
        });

        // Obligation-based tension
        obligations.forEach((obligation: any, oblIndex: number) => {
          const oblX = ((oblIndex * 7) % gridSize); // Pseudo-random distribution
          const oblY = ((oblIndex * 11) % gridSize);

          const distance = Math.sqrt((x - oblX) ** 2 + (y - oblY) ** 2);
          const influence = Math.max(0, 1 - distance / 6); // Smaller influence radius

          const oblTension = (obligation.tension_generated || 0) * influence;
          totalTension += oblTension;
          if (influence > 0.1) obligationContributions++;
        });

        // Actor coherence effect
        if (simulationState.actor_state) {
          const coherence = simulationState.actor_state.identity_coherence || 1.0;
          const centerX = gridSize / 2;
          const centerY = gridSize / 2;
          const distanceFromCenter = Math.sqrt((x - centerX) ** 2 + (y - centerY) ** 2);
          const maxDistance = Math.sqrt(2) * gridSize / 2;

          const coherenceEffect = (1 - coherence) * (1 - distanceFromCenter / maxDistance);
          totalTension += coherenceEffect;
        }

        // Normalize and scale tension
        const normalizedTension = Math.min(1.0, totalTension / 3.0);

        data.push({
          x,
          y,
          value: normalizedTension,
          intensity: normalizedTension,
          timestamp: step
        });
      }
    }

    return data;
  }, [simulationState]);

  // Color schemes for heatmap
  const colorSchemes = {
    viridis: [
      '#440154', '#3b528b', '#21918c', '#5ec962', '#fde725'
    ],
    plasma: [
      '#0d0887', '#46039f', '#7201a8', '#9c179e', '#bd3786', '#d8576b', '#ed7953', '#fb9f3a', '#fdca26', '#f0f921'
    ],
    inferno: [
      '#000004', '#1b0c42', '#4a0c6b', '#781c6d', '#a52c60', '#cf4446', '#ed6925', '#fb9b06', '#f7d13d', '#fcffa4'
    ],
    magma: [
      '#000004', '#180f3d', '#440f76', '#721f81', '#9e2f7f', '#cd4071', '#f1605d', '#fd9567', '#fec98d', '#fcfeb0'
    ]
  };

  // Get color for tension value
  const getColor = (value: number): string => {
    const colors = colorSchemes[colorScheme];
    const index = Math.floor(value * (colors.length - 1));
    return colors[Math.min(index, colors.length - 1)];
  };

  // Interpolate color between two points
  const interpolateColor = (color1: string, color2: string, factor: number): string => {
    const hex1 = color1.replace('#', '');
    const hex2 = color2.replace('#', '');

    const r1 = parseInt(hex1.substr(0, 2), 16);
    const g1 = parseInt(hex1.substr(2, 2), 16);
    const b1 = parseInt(hex1.substr(4, 2), 16);

    const r2 = parseInt(hex2.substr(0, 2), 16);
    const g2 = parseInt(hex2.substr(2, 2), 16);
    const b2 = parseInt(hex2.substr(4, 2), 16);

    const r = Math.round(r1 + (r2 - r1) * factor);
    const g = Math.round(g1 + (g2 - g1) * factor);
    const b = Math.round(b1 + (b2 - b1) * factor);

    return `#${r.toString(16).padStart(2, '0')}${g.toString(16).padStart(2, '0')}${b.toString(16).padStart(2, '0')}`;
  };

  // Draw heatmap
  useEffect(() => {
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

    const gridSize = 20;
    const cellSize = Math.min(canvas.width, canvas.height) / gridSize / zoomLevel;

    // Draw heatmap cells
    heatmapData.forEach(point => {
      const x = (point.x - gridSize / 2) * cellSize;
      const y = (point.y - gridSize / 2) * cellSize;

      ctx.fillStyle = getColor(point.value);
      ctx.fillRect(x, y, cellSize, cellSize);

      // Add intensity-based opacity
      ctx.globalAlpha = 0.3 + point.intensity * 0.7;
      ctx.fillRect(x, y, cellSize, cellSize);
      ctx.globalAlpha = 1;
    });

    // Draw contour lines if in contour mode
    if (viewMode === 'contour') {
      drawContours(ctx, heatmapData, gridSize, cellSize);
    }

    // Draw 3D effect if in 3D mode
    if (viewMode === '3d') {
      draw3DEffect(ctx, heatmapData, gridSize, cellSize);
    }

    ctx.restore();

    // Draw UI overlays
    drawUIOverlay(ctx);
  }, [heatmapData, viewMode, colorScheme, zoomLevel, panOffset, showLegend]);

  const drawContours = (ctx: CanvasRenderingContext2D, data: HeatmapData[], gridSize: number, cellSize: number) => {
    const contourLevels = [0.2, 0.4, 0.6, 0.8];

    contourLevels.forEach(level => {
      ctx.strokeStyle = getColor(level);
      ctx.lineWidth = 2;
      ctx.beginPath();

      // Simple contour detection (this would be more sophisticated in production)
      for (let x = 0; x < gridSize - 1; x++) {
        for (let y = 0; y < gridSize - 1; y++) {
          const current = data[y * gridSize + x].value;
          const right = data[y * gridSize + x + 1].value;
          const bottom = data[(y + 1) * gridSize + x].value;

          if ((current >= level && right < level) ||
              (current < level && right >= level) ||
              (current >= level && bottom < level) ||
              (current < level && bottom >= level)) {
            const plotX = (x - gridSize / 2) * cellSize;
            const plotY = (y - gridSize / 2) * cellSize;
            ctx.moveTo(plotX, plotY);
            ctx.lineTo(plotX + cellSize, plotY + cellSize);
          }
        }
      }

      ctx.stroke();
    });
  };

  const draw3DEffect = (ctx: CanvasRenderingContext2D, data: HeatmapData[], gridSize: number, cellSize: number) => {
    // Simple 3D effect using shadows and gradients
    data.forEach(point => {
      const x = (point.x - gridSize / 2) * cellSize;
      const y = (point.y - gridSize / 2) * cellSize;
      const height = point.value * cellSize * 2;

      // Draw shadow
      ctx.fillStyle = 'rgba(0, 0, 0, 0.3)';
      ctx.fillRect(x + 2, y + height + 2, cellSize, 2);

      // Draw 3D bar
      const gradient = ctx.createLinearGradient(x, y, x, y + height);
      gradient.addColorStop(0, getColor(point.value));
      gradient.addColorStop(1, getColor(point.value * 0.7));

      ctx.fillStyle = gradient;
      ctx.fillRect(x, y, cellSize, height);
    });
  };

  const drawUIOverlay = (ctx: CanvasRenderingContext2D) => {
    const canvas = canvasRef.current!;
    ctx.fillStyle = '#333';
    ctx.font = '14px Arial';
    ctx.textAlign = 'left';

    // Draw simulation info
    if (simulationState) {
      ctx.fillText(`Step: ${simulationState.current_step}`, 10, 30);
      ctx.fillText(`Tension: ${simulationState.total_tension.toFixed(2)}`, 10, 50);
      ctx.fillText(`View: ${viewMode}`, 10, 70);
      ctx.fillText(`Zoom: ${zoomLevel.toFixed(1)}x`, 10, 90);
    }

    // Draw legend
    if (showLegend) {
      drawLegend(ctx, canvas.width, canvas.height);
    }
  };

  const drawLegend = (ctx: CanvasRenderingContext2D, width: number, height: number) => {
    const legendWidth = 200;
    const legendHeight = 60;
    const legendX = width - legendWidth - 20;
    const legendY = 20;

    // Legend background
    ctx.fillStyle = 'rgba(255, 255, 255, 0.9)';
    ctx.fillRect(legendX, legendY, legendWidth, legendHeight);

    ctx.strokeStyle = '#ccc';
    ctx.lineWidth = 1;
    ctx.strokeRect(legendX, legendY, legendWidth, legendHeight);

    // Color gradient
    const colors = colorSchemes[colorScheme];
    const gradientWidth = legendWidth - 40;
    const gradientHeight = 20;

    for (let i = 0; i < colors.length - 1; i++) {
      const startX = legendX + 10 + (i / (colors.length - 1)) * gradientWidth;
      const endX = legendX + 10 + ((i + 1) / (colors.length - 1)) * gradientWidth;

      const gradient = ctx.createLinearGradient(startX, legendY + 10, endX, legendY + 10);
      gradient.addColorStop(0, colors[i]);
      gradient.addColorStop(1, colors[i + 1]);

      ctx.fillStyle = gradient;
      ctx.fillRect(startX, legendY + 10, endX - startX, gradientHeight);
    }

    // Labels
    ctx.fillStyle = '#333';
    ctx.font = '12px Arial';
    ctx.textAlign = 'center';
    ctx.fillText('Low', legendX + 10, legendY + 40);
    ctx.fillText('High', legendX + legendWidth - 10, legendY + 40);
    ctx.fillText('Tension Intensity', legendX + legendWidth / 2, legendY + 55);
  };

  // Mouse event handlers
  const handleMouseMove = (event: React.MouseEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const rect = canvas.getBoundingClientRect();
    const mouseX = event.clientX - rect.left;
    const mouseY = event.clientY - rect.top;

    // Convert to grid coordinates
    const gridSize = 20;
    const cellSize = Math.min(canvas.width, canvas.height) / gridSize / zoomLevel;

    const gridX = Math.floor((mouseX - canvas.width / 2 - panOffset.x) / (cellSize * zoomLevel) + gridSize / 2);
    const gridY = Math.floor((mouseY - canvas.height / 2 - panOffset.y) / (cellSize * zoomLevel) + gridSize / 2);

    if (gridX >= 0 && gridX < gridSize && gridY >= 0 && gridY < gridSize) {
      const dataPoint = heatmapData[gridY * gridSize + gridX];
      if (dataPoint) {
        setSelectedPoint({
          x: gridX,
          y: gridY,
          value: dataPoint.value
        });
      }
    } else {
      setSelectedPoint(null);
    }
  };

  const handleWheel = (event: React.WheelEvent<HTMLCanvasElement>) => {
    event.preventDefault();
    const zoomFactor = event.deltaY > 0 ? 0.9 : 1.1;
    setZoomLevel(prev => Math.max(0.1, Math.min(3, prev * zoomFactor)));
  };

  // Statistics calculation
  const heatmapStats = useMemo(() => {
    if (heatmapData.length === 0) return null;

    const values = heatmapData.map(d => d.value);
    const mean = values.reduce((a, b) => a + b, 0) / values.length;
    const max = Math.max(...values);
    const min = Math.min(...values);
    const variance = values.reduce((a, b) => a + Math.pow(b - mean, 2), 0) / values.length;
    const stdDev = Math.sqrt(variance);

    // Calculate hotspots (areas with high tension)
    const hotspots = heatmapData.filter(d => d.value > mean + stdDev).length;

    return {
      mean: mean.toFixed(3),
      max: max.toFixed(3),
      min: min.toFixed(3),
      stdDev: stdDev.toFixed(3),
      hotspots,
      totalPoints: heatmapData.length
    };
  }, [heatmapData]);

  return (
    <div className="tension-heatmap">
      {/* Controls */}
      <div className="heatmap-controls">
        <div className="control-group">
          <label>View Mode:</label>
          <select value={viewMode} onChange={(e) => setViewMode(e.target.value as any)}>
            <option value="2d">2D Heatmap</option>
            <option value="3d">3D Surface</option>
            <option value="contour">Contour Lines</option>
          </select>
        </div>

        <div className="control-group">
          <label>Color Scheme:</label>
          <select value={colorScheme} onChange={(e) => setColorScheme(e.target.value as any)}>
            <option value="viridis">Viridis</option>
            <option value="plasma">Plasma</option>
            <option value="inferno">Inferno</option>
            <option value="magma">Magma</option>
          </select>
        </div>

        <div className="control-group">
          <label>Interpolation:</label>
          <select value={interpolation} onChange={(e) => setInterpolation(e.target.value as any)}>
            <option value="nearest">Nearest</option>
            <option value="linear">Linear</option>
            <option value="cubic">Cubic</option>
          </select>
        </div>

        <div className="control-group">
          <label>
            <input
              type="checkbox"
              checked={showLegend}
              onChange={(e) => setShowLegend(e.target.checked)}
            />
            Show Legend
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
      <div className="heatmap-canvas-container">
        <canvas
          ref={canvasRef}
          width={600}
          height={400}
          onMouseMove={handleMouseMove}
          onWheel={handleWheel}
          className="heatmap-canvas"
        />
      </div>

      {/* Statistics Panel */}
      {heatmapStats && (
        <div className="heatmap-stats">
          <h4>Tension Distribution Statistics</h4>
          <div className="stats-grid">
            <div className="stat-item">
              <label>Mean:</label>
              <span>{heatmapStats.mean}</span>
            </div>
            <div className="stat-item">
              <label>Max:</label>
              <span>{heatmapStats.max}</span>
            </div>
            <div className="stat-item">
              <label>Min:</label>
              <span>{heatmapStats.min}</span>
            </div>
            <div className="stat-item">
              <label>Std Dev:</label>
              <span>{heatmapStats.stdDev}</span>
            </div>
            <div className="stat-item">
              <label>Hotspots:</label>
              <span>{heatmapStats.hotspots}</span>
            </div>
            <div className="stat-item">
              <label>Total Points:</label>
              <span>{heatmapStats.totalPoints}</span>
            </div>
          </div>
        </div>
      )}

      {/* Point Information */}
      {selectedPoint && (
        <div className="point-info">
          <h4>Point Information</h4>
          <div className="point-details">
            <div className="detail-item">
              <label>Position:</label>
              <span>({selectedPoint.x}, {selectedPoint.y})</span>
            </div>
            <div className="detail-item">
              <label>Tension Value:</label>
              <span>{selectedPoint.value.toFixed(3)}</span>
            </div>
            <div className="detail-item">
              <label>Intensity:</label>
              <span>{(selectedPoint.value * 100).toFixed(1)}%</span>
            </div>
          </div>
        </div>
      )}

      {/* Analytics Insights */}
      {analyticsData && analyticsData.results?.tension_analytics && (
        <div className="analytics-insights">
          <h4>Tension Analytics Insights</h4>
          <div className="insights-list">
            {analyticsData.results.tension_analytics.total_tension > 2.0 && (
              <div className="insight warning">
                ⚠️ High overall tension detected - potential system overload
              </div>
            )}
            {analyticsData.results.tension_analytics.tension_peaks?.length > 0 && (
              <div className="insight info">
                📍 {analyticsData.results.tension_analytics.tension_peaks.length} tension peaks identified
              </div>
            )}
            {analyticsData.results.tension_analytics.trend_direction === 'increasing' && (
              <div className="insight danger">
                📈 Tension is trending upward - monitor closely
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default TensionHeatmap;
