const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

class APIService {
  constructor() {
    this.baseURL = API_BASE_URL;
  }

  async request(endpoint, options = {}) {
    const url = `${this.baseURL}${endpoint}`;
    const config = {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      ...options,
    };

    try {
      const response = await fetch(url, config);
      
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.detail || `API Error: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('API Request Error:', error);
      throw error;
    }
  }

  // Employee endpoints
  async createOrGetEmployee(employeeData) {
    return this.request('/employees/', {
      method: 'POST',
      body: JSON.stringify(employeeData),
    });
  }

  async getEmployeeByFirebaseUid(firebaseUid) {
    return this.request(`/employees/firebase/${firebaseUid}`);
  }

  async getEmployee(employeeId) {
    return this.request(`/employees/${employeeId}`);
  }

  async refreshEmployeeProject(employeeId) {
    // Re-fetch employee data to get the latest active project
    return this.request(`/employees/${employeeId}`);
  }

  async getAssignedProject(employeeId) {
    // Get the original BOOKED/PROPOSED project (not manually created ones)
    return this.request(`/employees/${employeeId}/assigned-project`);
  }

  async addEmployeeProject(employeeId, projectData) {
    return this.request(`/employees/${employeeId}/projects`, {
      method: 'POST',
      body: JSON.stringify(projectData),
    });
  }

  async setupProject(employeeId, projectData) {
    // For manual project setup when employee has no assigned project
    return this.request(`/employees/${employeeId}/setup-project`, {
      method: 'POST',
      body: JSON.stringify(projectData),
    });
  }

  async getEmployeeProjects(employeeId) {
    return this.request(`/employees/${employeeId}/projects`);
  }

  // Session endpoints
  async createSession(sessionData) {
    return this.request('/chat/session/create', {
      method: 'POST',
      body: JSON.stringify(sessionData),
    });
  }

  async getSession(sessionId) {
    return this.request(`/sessions/${sessionId}`);
  }

  async endSession(sessionId) {
    return this.request(`/sessions/${sessionId}/end`, {
      method: 'POST',
    });
  }

  async getSessionAnalysis(sessionId) {
    return this.request(`/sessions/${sessionId}/analysis`);
  }

  async getSessionHistory(sessionId) {
    return this.request(`/chat/session/${sessionId}/history`);
  }

  // Chat endpoints
  async sendMessage(sessionId, content, timeSpent = null) {
    const payload = { 
      session_id: sessionId, 
      message: content 
    };
    
    // Only include time_spent if provided
    if (timeSpent !== null) {
      payload.time_spent = timeSpent;
    }
    
    return this.request('/chat/message', {
      method: 'POST',
      body: JSON.stringify(payload),
    });
  }

  // Voice endpoints (placeholder for future implementation)
  async sendVoiceMessage(sessionId, transcript) {
    return this.request('/voice/message', {
      method: 'POST',
      body: JSON.stringify({ sessionId, transcript }),
    });
  }

  // Health check
  async healthCheck() {
    return this.request('/health');
  }
}

export default new APIService();