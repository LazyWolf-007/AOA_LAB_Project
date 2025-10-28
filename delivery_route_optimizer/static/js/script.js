// Global variables
let points = [];
let distanceMatrix = [];
let currentResults = {};
let currentMode = 'single'; // 'single' or 'multi'

// DOM elements
const numDriversInput = document.getElementById('numDrivers');
const addPointBtn = document.getElementById('addPointBtn');
const pointsTable = document.getElementById('pointsTable');
const generateMatrixBtn = document.getElementById('generateMatrixBtn');
const loadSampleBtn = document.getElementById('loadSampleBtn');
const runGreedyBtn = document.getElementById('runGreedyBtn');
const runDPBtn = document.getElementById('runDPBtn');
const runBBBtn = document.getElementById('runBBBtn');
const compareAllBtn = document.getElementById('compareAllBtn');
const runTSPBtn = document.getElementById('runTSPBtn');
const loadHistoryBtn = document.getElementById('loadHistoryBtn');
const resultsSection = document.getElementById('resultsSection');
const resultsContent = document.getElementById('resultsContent');
const comparisonSection = document.getElementById('comparisonSection');
const comparisonContent = document.getElementById('comparisonContent');
const historyContent = document.getElementById('historyContent');
const loadingOverlay = document.getElementById('loadingOverlay');
const toastContainer = document.getElementById('toastContainer');

// Event listeners
document.addEventListener('DOMContentLoaded', function() {
    addPointBtn.addEventListener('click', addDeliveryPoint);
    generateMatrixBtn.addEventListener('click', generateDistanceMatrix);
    loadSampleBtn.addEventListener('click', loadSampleData);
    runGreedyBtn.addEventListener('click', () => runAlgorithm('greedy'));
    runDPBtn.addEventListener('click', () => runAlgorithm('dp'));
    runBBBtn.addEventListener('click', () => runAlgorithm('bb'));
    compareAllBtn.addEventListener('click', compareAllAlgorithms);
    runTSPBtn.addEventListener('click', runTSPMode);
    loadHistoryBtn.addEventListener('click', loadHistory);
    
    // Listen for mode change
    document.querySelectorAll('input[name="mode"]').forEach(radio => {
        radio.addEventListener('change', function() {
            currentMode = this.value;
            updateUIForMode();
        });
    });
    
    // Add initial point
    addDeliveryPoint();
});

// Add delivery point
function addDeliveryPoint() {
    const tbody = pointsTable.querySelector('tbody');
    const row = document.createElement('tr');
    
    const pointId = points.length + 1;
    row.innerHTML = `
        <td><input type="text" placeholder="Location ${pointId}" value="Location ${pointId}"></td>
        <td><input type="number" step="0.000001" placeholder="Latitude" value="${(Math.random() * 0.1 + 40.7).toFixed(6)}"></td>
        <td><input type="number" step="0.000001" placeholder="Longitude" value="${(Math.random() * 0.1 - 74.0).toFixed(6)}"></td>
        <td>
            <button class="btn btn-outline" onclick="removePoint(this)" style="padding: 5px 10px; font-size: 0.9rem;">
                <i class="fas fa-trash"></i>
            </button>
        </td>
    `;
    
    tbody.appendChild(row);
    updatePointsArray();
}

// Remove delivery point
function removePoint(button) {
    const row = button.closest('tr');
    row.remove();
    updatePointsArray();
}

// Update points array from table
function updatePointsArray() {
    const tbody = pointsTable.querySelector('tbody');
    const rows = tbody.querySelectorAll('tr');
    
    points = [];
    rows.forEach((row, index) => {
        const inputs = row.querySelectorAll('input');
        if (inputs.length >= 3) {
            const name = inputs[0].value || `Location ${index + 1}`;
            const lat = parseFloat(inputs[1].value) || 0;
            const lng = parseFloat(inputs[2].value) || 0;
            
            if (lat !== 0 || lng !== 0) {
                points.push({
                    id: index + 1,
                    name: name,
                    lat: lat,
                    lng: lng
                });
            }
        }
    });
    
    updateAlgorithmButtons();
}

// Update algorithm button states
function updateAlgorithmButtons() {
    const hasPoints = points.length >= 2;
    const hasMatrix = distanceMatrix.length > 0;
    const canRun = hasPoints && hasMatrix;
    
    runGreedyBtn.disabled = !canRun;
    runDPBtn.disabled = !canRun;
    runBBBtn.disabled = !canRun;
    compareAllBtn.disabled = !canRun;
    runTSPBtn.disabled = !canRun;
}

// Update UI based on mode
function updateUIForMode() {
    // Update button labels or visibility based on mode if needed
    // For now, we'll just keep the same UI but change functionality
}

// Generate distance matrix
async function generateDistanceMatrix() {
    if (points.length < 2) {
        showToast('Please add at least 2 delivery points', 'warning');
        return;
    }
    
    showLoading('Generating distance matrix...');
    
    try {
        // Send points to backend
        const response = await fetch('/api/points', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ points: points })
        });
        
        if (!response.ok) {
            throw new Error('Failed to generate distance matrix');
        }
        
        const result = await response.json();
        distanceMatrix = await getDistanceMatrix();
        
        showToast(`Distance matrix generated for ${points.length} points`, 'success');
        updateAlgorithmButtons();
        
    } catch (error) {
        showToast(`Error: ${error.message}`, 'error');
    } finally {
        hideLoading();
    }
}

// Get distance matrix from backend
async function getDistanceMatrix() {
    const response = await fetch('/api/points');
    const data = await response.json();
    
    // Calculate distance matrix (simplified - in real app this would come from backend)
    const matrix = [];
    for (let i = 0; i < points.length; i++) {
        matrix[i] = [];
        for (let j = 0; j < points.length; j++) {
            if (i === j) {
                matrix[i][j] = 0;
            } else {
                // Calculate Euclidean distance
                const dx = points[i].lat - points[j].lat;
                const dy = points[i].lng - points[j].lng;
                matrix[i][j] = Math.sqrt(dx * dx + dy * dy) * 100; // Scale factor
            }
        }
    }
    
    return matrix;
}

// Load sample data
function loadSampleData() {
    const samplePoints = [
        { id: 1, name: 'Depot', lat: 40.7128, lng: -74.0060 },
        { id: 2, name: 'Location A', lat: 40.7589, lng: -73.9851 },
        { id: 3, name: 'Location B', lat: 40.7505, lng: -73.9934 },
        { id: 4, name: 'Location C', lat: 40.7614, lng: -73.9776 },
        { id: 5, name: 'Location D', lat: 40.7505, lng: -73.9934 },
        { id: 6, name: 'Location E', lat: 40.7489, lng: -73.9857 },
        { id: 7, name: 'Location F', lat: 40.7614, lng: -73.9776 },
        { id: 8, name: 'Location G', lat: 40.7589, lng: -73.9851 }
    ];
    
    // Clear existing points
    const tbody = pointsTable.querySelector('tbody');
    tbody.innerHTML = '';
    
    // Add sample points
    samplePoints.forEach(point => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td><input type="text" value="${point.name}"></td>
            <td><input type="number" step="0.000001" value="${point.lat}"></td>
            <td><input type="number" step="0.000001" value="${point.lng}"></td>
            <td>
                <button class="btn btn-outline" onclick="removePoint(this)" style="padding: 5px 10px; font-size: 0.9rem;">
                    <i class="fas fa-trash"></i>
                </button>
            </td>
        `;
        tbody.appendChild(row);
    });
    
    updatePointsArray();
    showToast('Sample data loaded successfully', 'success');
}

// Run single algorithm
async function runAlgorithm(algorithmName) {
    if (points.length < 2) {
        showToast('Please add at least 2 delivery points', 'warning');
        return;
    }
    
    const numDrivers = parseInt(numDriversInput.value);
    if (numDrivers < 1 || numDrivers >= points.length) {
        showToast('Invalid number of drivers', 'warning');
        return;
    }
    
    showLoading(`Running ${algorithmName} algorithm...`);
    
    try {
        const response = await fetch(`/api/run/${algorithmName}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ 
                num_drivers: numDrivers 
            })
        });
        
        if (!response.ok) {
            throw new Error(`Failed to run ${algorithmName} algorithm`);
        }
        
        const result = await response.json();
        currentResults[algorithmName] = result;
        
        displayResults(result, algorithmName);
        showToast(`${algorithmName} algorithm completed successfully`, 'success');
        
    } catch (error) {
        showToast(`Error: ${error.message}`, 'error');
    } finally {
        hideLoading();
    }
}

// Run TSP mode
async function runTSPMode() {
    if (points.length < 2) {
        showToast('Please add at least 2 delivery points', 'warning');
        return;
    }
    
    const numDrivers = parseInt(numDriversInput.value);
    if (numDrivers < 1 || numDrivers >= points.length) {
        showToast('Invalid number of drivers', 'warning');
        return;
    }
    
    showLoading(`Running TSP in ${currentMode} mode...`);
    
    try {
        const response = await fetch('/api/run/tsp', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ 
                mode: currentMode,
                num_drivers: numDrivers 
            })
        });
        
        if (!response.ok) {
            throw new Error('Failed to run TSP mode');
        }
        
        const result = await response.json();
        
        if (currentMode === 'single') {
            displaySingleDriverTSPResult(result);
        } else {
            displayMultiDriverTSPResult(result);
        }
        
        showToast('TSP mode completed successfully', 'success');
        
    } catch (error) {
        showToast(`Error: ${error.message}`, 'error');
    } finally {
        hideLoading();
    }
}

// Compare all algorithms
async function compareAllAlgorithms() {
    if (points.length < 2) {
        showToast('Please add at least 2 delivery points', 'warning');
        return;
    }
    
    const numDrivers = parseInt(numDriversInput.value);
    if (numDrivers < 1 || numDrivers >= points.length) {
        showToast('Invalid number of drivers', 'warning');
        return;
    }
    
    showLoading('Running all algorithms for comparison...');
    
    try {
        const response = await fetch('/api/run/all', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ 
                num_drivers: numDrivers 
            })
        });
        
        if (!response.ok) {
            throw new Error('Failed to run comparison');
        }
        
        const data = await response.json();
        currentResults = data.results;
        
        displayComparison(data);
        showToast('All algorithms completed successfully', 'success');
        
    } catch (error) {
        showToast(`Error: ${error.message}`, 'error');
    } finally {
        hideLoading();
    }
}

// Display results
function displayResults(result, algorithmName) {
    resultsSection.style.display = 'block';
    
    const algorithmNames = {
        'greedy': 'Greedy Algorithm',
        'dp': 'Dynamic Programming',
        'branch_bound': 'Branch & Bound'
    };
    
    let html = `
        <div class="algorithm-header">
            <h3>${algorithmNames[algorithmName] || algorithmName}</h3>
        </div>
        
        <div class="metrics-row">
            <div class="metric-card">
                <span class="metric-label">Total Distance:</span>
                <span class="metric-value">${result.total_distance.toFixed(2)}</span>
            </div>
            <div class="metric-card">
                <span class="metric-label">Execution Time:</span>
                <span class="metric-value">${result.execution_time.toFixed(3)} ms</span>
            </div>
            <div class="metric-card">
                <span class="metric-label">Fairness Score:</span>
                <span class="metric-value">${(result.fairness_score * 100).toFixed(1)}%</span>
            </div>
        </div>
        
        <table class="results-table">
            <thead>
                <tr>
                    <th>Driver ID</th>
                    <th>Assigned Points</th>
                    <th>Route Distance</th>
                    <th>Number of Points</th>
                </tr>
            </thead>
            <tbody>
    `;
    
    result.routes.forEach(route => {
        const pointsList = route.assigned_points.map(id => {
            const point = points.find(p => p.id === id);
            return point ? point.name : `Point ${id}`;
        }).join(', ');
        
        html += `
            <tr>
                <td>${route.driver_id}</td>
                <td>${pointsList}</td>
                <td>${route.total_distance.toFixed(2)}</td>
                <td>${route.num_points}</td>
            </tr>
        `;
    });
    
    html += `
            </tbody>
        </table>
    `;
    
    resultsContent.innerHTML = html;
}

// Display single driver TSP result
function displaySingleDriverTSPResult(result) {
    resultsSection.style.display = 'block';
    
    // Build route string
    const routePoints = result.route.map(index => {
        const point = points[index];
        return point ? point.name : `Point ${index}`;
    }).join(' → ');
    
    let html = `
        <div class="algorithm-header">
            <h3>TSP (Held-Karp) - Single Driver Mode</h3>
        </div>
        
        <div class="metrics-row">
            <div class="metric-card">
                <span class="metric-label">Total Distance:</span>
                <span class="metric-value">${result.total_distance.toFixed(2)}</span>
            </div>
            <div class="metric-card">
                <span class="metric-label">Execution Time:</span>
                <span class="metric-value">${result.execution_time_ms.toFixed(3)} ms</span>
            </div>
        </div>
        
        <div class="route-display">
            <h4>Optimal Route:</h4>
            <p>${routePoints}</p>
        </div>
    `;
    
    resultsContent.innerHTML = html;
}

// Display multi driver TSP result
function displayMultiDriverTSPResult(data) {
    resultsSection.style.display = 'block';
    
    let html = `
        <div class="algorithm-header">
            <h3>TSP (Held-Karp) - Multi Driver Mode</h3>
        </div>
    `;
    
    // Display results for each algorithm
    for (const [algoName, result] of Object.entries(data.algorithms)) {
        if (result.error) {
            html += `
                <div class="algorithm-result">
                    <h4>${algoName.toUpperCase()} Algorithm</h4>
                    <p class="text-error">Error: ${result.error}</p>
                </div>
            `;
            continue;
        }
        
        html += `
            <div class="algorithm-result">
                <h4>${algoName.toUpperCase()} Algorithm</h4>
                <div class="metrics-row">
                    <div class="metric-card">
                        <span class="metric-label">Total Distance:</span>
                        <span class="metric-value">${result.total_distance.toFixed(2)}</span>
                    </div>
                    <div class="metric-card">
                        <span class="metric-label">Execution Time:</span>
                        <span class="metric-value">${result.execution_time_ms.toFixed(3)} ms</span>
                    </div>
                    <div class="metric-card">
                        <span class="metric-label">Fairness Score:</span>
                        <span class="metric-value">${(result.fairness_score * 100).toFixed(1)}%</span>
                    </div>
                </div>
                
                <table class="results-table">
                    <thead>
                        <tr>
                            <th>Driver ID</th>
                            <th>Route</th>
                            <th>Distance</th>
                        </tr>
                    </thead>
                    <tbody>
        `;
        
        result.drivers.forEach((driver, index) => {
            // Build route string
            const routePoints = driver.route.map(pointId => {
                const point = points.find(p => p.id === pointId);
                return point ? point.name : `Point ${pointId}`;
            }).join(' → ');
            
            html += `
                        <tr>
                            <td>${index + 1}</td>
                            <td>${routePoints}</td>
                            <td>${driver.distance.toFixed(2)}</td>
                        </tr>
            `;
        });
        
        html += `
                    </tbody>
                </table>
            </div>
        `;
    }
    
    resultsContent.innerHTML = html;
}

// Display comparison
function displayComparison(data) {
    resultsSection.style.display = 'block';
    comparisonSection.style.display = 'block';
    
    const algorithms = ['greedy', 'dp', 'branch_bound'];
    const algorithmNames = {
        'greedy': 'Greedy',
        'dp': 'Dynamic Programming',
        'branch_bound': 'Branch & Bound'
    };
    
    let html = `
        <div class="comparison-summary">
            <h4>Best Performance:</h4>
            <p><strong>Shortest Distance:</strong> ${algorithmNames[data.comparison.best_distance]}</p>
            <p><strong>Fastest Execution:</strong> ${algorithmNames[data.comparison.fastest]}</p>
            <p><strong>Most Fair:</strong> ${algorithmNames[data.comparison.fairest]}</p>
        </div>
        
        <table class="comparison-table">
            <thead>
                <tr>
                    <th>Algorithm</th>
                    <th>Total Distance</th>
                    <th>Execution Time (ms)</th>
                    <th>Fairness Score</th>
                </tr>
            </thead>
            <tbody>
    `;
    
    algorithms.forEach(algo => {
        const result = data.results[algo];
        if (result && !result.error) {
            const isBestDistance = algo === data.comparison.best_distance;
            const isFastest = algo === data.comparison.fastest;
            const isFairest = algo === data.comparison.fairest;
            
            html += `
                <tr>
                    <td class="algorithm-name">${algorithmNames[algo]}</td>
                    <td class="${isBestDistance ? 'best-metric' : ''}">${result.total_distance.toFixed(2)}</td>
                    <td class="${isFastest ? 'best-metric' : ''}">${result.execution_time.toFixed(3)}</td>
                    <td class="${isFairest ? 'best-metric' : ''}">${(result.fairness_score * 100).toFixed(1)}%</td>
                </tr>
            `;
        } else {
            html += `
                <tr>
                    <td class="algorithm-name">${algorithmNames[algo]}</td>
                    <td colspan="3" class="text-error">Error: ${result?.error || 'Unknown error'}</td>
                </tr>
            `;
        }
    });
    
    html += `
            </tbody>
        </table>
    `;
    
    comparisonContent.innerHTML = html;
}

// Load history
async function loadHistory() {
    showLoading('Loading execution history...');
    
    try {
        const response = await fetch('/api/results');
        const data = await response.json();
        
        let html = '';
        if (data.results.length === 0) {
            html = '<p>No execution history found.</p>';
        } else {
            data.results.forEach(result => {
                html += `
                    <div class="history-item">
                        <h4>${result.algorithm_name} - ${result.num_drivers} drivers</h4>
                        <p>Distance: ${result.total_distance.toFixed(2)} | Time: ${result.execution_time.toFixed(3)}ms | Fairness: ${(result.fairness_score * 100).toFixed(1)}%</p>
                        <p><small>${new Date(result.timestamp).toLocaleString()}</small></p>
                    </div>
                `;
            });
        }
        
        historyContent.innerHTML = html;
        showToast('History loaded successfully', 'success');
        
    } catch (error) {
        showToast(`Error loading history: ${error.message}`, 'error');
    } finally {
        hideLoading();
    }
}

// Show loading overlay
function showLoading(message = 'Loading...') {
    const spinner = loadingOverlay.querySelector('.loading-spinner p');
    spinner.textContent = message;
    loadingOverlay.style.display = 'flex';
}

// Hide loading overlay
function hideLoading() {
    loadingOverlay.style.display = 'none';
}

// Show toast notification
function showToast(message, type = 'success') {
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    
    toastContainer.appendChild(toast);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (toast.parentNode) {
            toast.parentNode.removeChild(toast);
        }
    }, 5000);
}

// Utility functions
function formatNumber(num, decimals = 2) {
    return parseFloat(num).toFixed(decimals);
}

function formatTime(ms) {
    if (ms < 1000) {
        return `${ms.toFixed(3)} ms`;
    } else {
        return `${(ms / 1000).toFixed(3)} s`;
    }
}
