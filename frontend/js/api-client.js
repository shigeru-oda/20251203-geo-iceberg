// API base URL - defaults to same origin
const API_BASE_URL = window.location.origin;

/**
 * Fetch polygons from the backend API
 * @param {string} dataType - Either 'geometry' or 'geography'
 * @returns {Promise<Array>} Array of polygon objects
 */
async function fetchPolygons(dataType) {
    if (dataType !== 'geometry' && dataType !== 'geography') {
        throw new Error(`Invalid data type: ${dataType}. Must be 'geometry' or 'geography'`);
    }

    const url = `${API_BASE_URL}/api/polygons/${dataType}`;
    
    try {
        const response = await fetch(url);
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(
                `Failed to fetch ${dataType} polygons: ${response.status} ${response.statusText}. ${errorData.message || ''}`
            );
        }
        
        const data = await response.json();
        
        // Validate response structure
        if (!data.polygons || !Array.isArray(data.polygons)) {
            throw new Error(`Invalid response format: expected 'polygons' array`);
        }
        
        return data.polygons;
    } catch (error) {
        console.error(`Error fetching ${dataType} polygons:`, error);
        throw error;
    }
}

/**
 * Check backend health status
 * @returns {Promise<Object>} Health status object
 */
async function checkHealth() {
    const url = `${API_BASE_URL}/api/health`;
    
    try {
        const response = await fetch(url);
        
        if (!response.ok) {
            throw new Error(`Health check failed: ${response.status} ${response.statusText}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('Health check error:', error);
        throw error;
    }
}
