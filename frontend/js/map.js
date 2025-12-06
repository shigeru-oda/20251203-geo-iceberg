// USA center coordinates
const USA_CENTER = [39.8283, -98.5795]; // [lat, lon] - Geographic center of USA
const DEFAULT_ZOOM = 4; // Zoom level to show entire USA

// Map instances
let geometryMap = null;
let geographyMap = null;

// Polygon layers
let geometryPolygons = [];
let geographyPolygons = [];

/**
 * Initialize both Leaflet map instances
 */
function initializeMaps() {
    // Initialize Geometry map
    geometryMap = L.map('geometry-map', {
        center: USA_CENTER,
        zoom: DEFAULT_ZOOM,
        zoomControl: true,
        scrollWheelZoom: true
    });

    // Add tile layer to Geometry map
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors',
        maxZoom: 19
    }).addTo(geometryMap);

    // Initialize Geography map
    geographyMap = L.map('geography-map', {
        center: USA_CENTER,
        zoom: DEFAULT_ZOOM,
        zoomControl: true,
        scrollWheelZoom: true
    });

    // Add tile layer to Geography map
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors',
        maxZoom: 19
    }).addTo(geographyMap);

    console.log('Maps initialized successfully');
}

/**
 * Load and render polygons on both maps
 */
async function loadPolygons() {
    try {
        // Fetch geometry polygons
        const geometryData = await fetchPolygons('geometry');
        renderPolygons(geometryMap, geometryData, '#3498db', 'geometry');
        
        // Fetch geography polygons
        const geographyData = await fetchPolygons('geography');
        renderPolygons(geographyMap, geographyData, '#e74c3c', 'geography');
        
        console.log(`Loaded ${geometryData.length} geometry polygons and ${geographyData.length} geography polygons`);
    } catch (error) {
        console.error('Error loading polygons:', error);
        alert('Failed to load polygon data. Please check the backend connection.');
    }
}

/**
 * Render polygons on a map
 * @param {L.Map} map - Leaflet map instance
 * @param {Array} polygons - Array of GeoJSON polygon features
 * @param {string} color - Color for polygon fill and border
 * @param {string} dataType - 'geometry' or 'geography'
 */
function renderPolygons(map, polygons, color, dataType) {
    if (!map || !polygons || !Array.isArray(polygons)) {
        console.error('Invalid parameters for renderPolygons');
        return;
    }

    polygons.forEach(feature => {
        try {
            // Extract data from GeoJSON Feature format
            const properties = feature.properties || {};
            const geometry = feature.geometry || {};
            const coordinates = geometry.coordinates ? geometry.coordinates[0] : null;
            
            // Validate polygon structure
            if (!coordinates || !Array.isArray(coordinates)) {
                console.warn('Invalid polygon coordinates:', feature);
                return;
            }

            // Convert coordinates to Leaflet format [lat, lon]
            const leafletCoords = coordinates.map(coord => {
                // Backend sends [lon, lat], Leaflet expects [lat, lon]
                return [coord[1], coord[0]];
            });

            // Create polygon layer
            const polygonLayer = L.polygon(leafletCoords, {
                color: color,
                fillColor: color,
                fillOpacity: 0.15,  // 半透明にして背景の地図が見えるように
                weight: 2,
                opacity: 0.6  // 境界線も少し薄く
            }).addTo(map);

            // Store polygon data for click handler
            polygonLayer.polygonData = {
                id: properties.id,
                name: properties.name,
                dataType: properties.data_type || dataType,
                coordinateCount: properties.coordinate_count || coordinates.length
            };

            // Add to tracking array
            if (dataType === 'geometry') {
                geometryPolygons.push(polygonLayer);
            } else {
                geographyPolygons.push(polygonLayer);
            }

            // Add click event listener
            polygonLayer.on('click', handlePolygonClick);

        } catch (error) {
            console.error('Error rendering polygon:', feature, error);
        }
    });

    console.log(`Rendered ${polygons.length} ${dataType} polygons`);
}

/**
 * Handle polygon click event
 */
function handlePolygonClick(e) {
    // Prevent event from bubbling to map
    L.DomEvent.stopPropagation(e);
    
    const polygonData = e.target.polygonData;
    
    if (!polygonData) {
        console.warn('No polygon data found');
        return;
    }
    
    // Display polygon information
    displayPolygonInfo(polygonData);
}

/**
 * Display polygon information in the info panel
 * @param {Object} polygonData - Polygon data object
 */
function displayPolygonInfo(polygonData) {
    const infoPanel = document.getElementById('polygon-info');
    const infoId = document.getElementById('info-id');
    const infoType = document.getElementById('info-type');
    const infoCoords = document.getElementById('info-coords');
    
    if (!infoPanel || !infoId || !infoType || !infoCoords) {
        console.error('Info panel elements not found');
        return;
    }
    
    // Update info panel content
    infoId.textContent = polygonData.id || 'N/A';
    infoType.textContent = polygonData.dataType || 'N/A';
    infoCoords.textContent = polygonData.coordinateCount || 'N/A';
    
    // Show info panel
    infoPanel.classList.remove('hidden');
}

/**
 * Clear polygon information display
 */
function clearPolygonInfo() {
    const infoPanel = document.getElementById('polygon-info');
    
    if (infoPanel) {
        infoPanel.classList.add('hidden');
    }
}

/**
 * Setup map click handlers to clear info when clicking outside polygons
 */
function setupMapClickHandlers() {
    if (geometryMap) {
        geometryMap.on('click', clearPolygonInfo);
    }
    
    if (geographyMap) {
        geographyMap.on('click', clearPolygonInfo);
    }
}

// Initialize maps when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    initializeMaps();
    setupMapClickHandlers();
    loadPolygons();
});
