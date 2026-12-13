
import { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import PageBackground from '../../components/layout/PageBackground/PageBackground';
import Container from '../../components/layout/Container/Container';
import Header from '../../components/layout/Header/Header';
import Card from '../../components/ui/Card/Card';
import Button from '../../components/ui/Button/Button';
import Avatar from '../../components/ui/Avatar/Avatar';
import ProjectSetupModal from '../../components/ui/ProjectSetupModal/ProjectSetupModal';
import apiService from '../../services/api';
import './Dashboard.css';

const Dashboard = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const [employee, setEmployee] = useState(null);
  const [activeProject, setActiveProject] = useState(null);
  const [loading, setLoading] = useState(false);
  const [setupLoading, setSetupLoading] = useState(false);
  const [error, setError] = useState(null);
  const [showProjectSetup, setShowProjectSetup] = useState(false);

  // Initialize employee
  const initializeEmployee = useCallback(async () => {
    if (!user) return;

    try {
      setLoading(true);

      // Try to get existing employee or create new one
      const employeeData = {
        firebase_uid: user.uid,
        email: user.email,
        name: user.displayName || user.email.split('@')[0]
      };

      console.log('Initializing employee with:', employeeData);

      const employeeResponse = await apiService.createOrGetEmployee(employeeData);

      console.log('Employee response:', employeeResponse);

      setEmployee(employeeResponse);

      // Check if employee has an active project
      if (employeeResponse.active_project) {
        setActiveProject(employeeResponse.active_project);
      } else if (
        employeeResponse.project_status === 'none' ||
        !employeeResponse.project_status
      ) {
        // No active project - show setup modal
        setShowProjectSetup(true);
      }
    } catch (error) {
      console.error('Error initializing employee:', error);
      setError('Failed to initialize user profile');
    } finally {
      setLoading(false);
    }
  }, [user]);

  useEffect(() => {
    if (user) {
      initializeEmployee();
    }
  }, [user, initializeEmployee]);

  const handleProjectSetup = async (projectData) => {
    if (!employee) return;

    setSetupLoading(true);

    try {
      // Check if employee is BOOKED or PROPOSED - don't save to DB, just use locally
      const isAssigned =
        employee.project_status === 'booked' ||
        employee.project_status === 'proposed';

      if (isAssigned) {
        // Employee is assigned to a project - just update local state
        console.log(
          'Employee is assigned - using project data locally (not saving to DB)'
        );

        setActiveProject({
          ...projectData,
          id: activeProject?.id,
          status: employee.project_status
        });

        setShowProjectSetup(false);
      } else {
        // Employee has no assignment - save to DB for persistence
        const project = await apiService.setupProject(employee.id, projectData);

        setActiveProject(project);
        setShowProjectSetup(false);
      }
    } catch (error) {
      console.error('Error setting up project:', error);
      setError('Failed to save project details. Please try again.');
    } finally {
      setSetupLoading(false);
    }
  };

  const handleRefreshProject = async () => {
    if (!employee) {
      console.log('No employee found for refresh');
      return null;
    }

    try {
      console.log('Fetching assigned project for employee:', employee.id);

      const response = await apiService.getAssignedProject(employee.id);

      console.log('Assigned project response:', response);

      if (response.assigned_project) {
        console.log('Found assigned project:', response.assigned_project);
        return response.assigned_project;
      }

      console.log('No assigned project found');
      return null;
    } catch (error) {
      console.error('Error fetching assigned project:', error);
      return null;
    }
  };

  const startInterview = async (mode) => {
    if (!employee) {
      setError('User profile not initialized. Please refresh the page.');
      return;
    }

    // If no active project, show setup modal
    if (!activeProject) {
      setShowProjectSetup(true);
      return;
    }

    setLoading(true);
    setError(null);

    try {
      // Create interview session using active project data
      const sessionData = {
        employee_id: employee.id,
        project_id: activeProject.id,
        session_type: mode,
        client_name: activeProject.client_name,
        role: activeProject.role,
        skills: activeProject.skills,
        experience_level: activeProject.experience_level
      };

      console.log('Creating session with data:', sessionData);

      const sessionResponse = await apiService.createSession(sessionData);

      console.log('Session response:', sessionResponse);

      // Navigate to appropriate interview mode
      const navigationState = {
        state: {
          sessionData: {
            employee_id: employee.id,
            project_id: activeProject.id,
            role: sessionResponse.role,
            client: sessionResponse.client_name,
            skills: sessionResponse.skills,
            mode,
            welcomeMessage: sessionResponse.welcome_message,
            experienceLevel: sessionResponse.experience_level
          },
          sessionId: sessionResponse.session_id || sessionResponse.id
        }
      };

      if (mode === 'chat') {
        navigate('/interview', navigationState);
      } else {
        navigate('/meet', navigationState);
      }
    } catch (error) {
      console.error('Error creating session:', error);
      console.error('Error details:', error.message);

      setError(
        `Failed to start interview session: ${
          error.message || 'Please try again.'
        }`
      );
    } finally {
      setLoading(false);
    }
  };

  const getProjectStatusBadge = () => {
    if (!activeProject) return null;

    const statusConfig = {
      proposed: { label: 'Proposed', color: '#f59e0b' },
      booked: { label: 'Booked', color: '#10b981' },
      none: { label: 'Practice', color: '#6366f1' }
    };

    const config = statusConfig[activeProject.status] || statusConfig.none;

    return (
      <span
        className="project-status-badge"
        style={{ backgroundColor: config.color }}
      >
        {config.label}
      </span>
    );
  };

  return (
    <PageBackground variant="default">
      <Header
        title="Interview Dashboard"
        actions={
          <>
            <Avatar src={user?.photoURL} alt={user?.displayName} size="md" />

            <Button variant="ghost" size="md" onClick={logout}>
              Logout
            </Button>
          </>
        }
      />

      {/* Project Setup Modal */}
      <ProjectSetupModal
        isOpen={showProjectSetup}
        onClose={() => setShowProjectSetup(false)}
        onSubmit={handleProjectSetup}
        loading={setupLoading}
        canClose={!!activeProject}
        initialData={activeProject}
        onRefreshProject={handleRefreshProject}
        isBookedOrProposed={
          employee?.project_status === 'booked' ||
          employee?.project_status === 'proposed'
        }
      />

      <Container size="lg">
        <div className="dashboard-content">
          {error && (
            <div className="error-banner">
              {error}
              <button onClick={() => setError(null)}>×</button>
            </div>
          )}

          <div className="dashboard-hero">
            <h1 className="hero-title">
              Welcome back,{' '}
              <span className="hero-name">
                {user?.displayName || 'User'}
              </span>
            </h1>

            <p className="hero-subtitle">
              {loading
                ? 'Loading...'
                : 'Choose your interview mode and start practicing'}
            </p>
          </div>

          {/* Active Project Card */}
          {activeProject && (
            <Card className="project-info-card">
              <div className="project-info-header">
                <div className="project-info-title">
                  <h3>📋 Interview Preparation</h3>
                  {getProjectStatusBadge()}
                </div>

                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => setShowProjectSetup(true)}
                >
                  Change
                </Button>
              </div>

              <div className="project-info-details">
                <div className="project-detail">
                  <span className="detail-label">Client</span>
                  <span className="detail-value">
                    {activeProject.client_name}
                  </span>
                </div>

                <div className="project-detail">
                  <span className="detail-label">Role</span>
                  <span className="detail-value">
                    {activeProject.role}
                  </span>
                </div>

                <div className="project-detail">
                  <span className="detail-label">Level</span>
                  <span
                    className="detail-value"
                    style={{ textTransform: 'capitalize' }}
                  >
                    {activeProject.experience_level}
                  </span>
                </div>
              </div>

              <div className="project-skills">
                {activeProject.skills?.map((skill, i) => (
                  <span key={i} className="skill-tag">
                    {skill}
                  </span>
                ))}
              </div>
            </Card>
          )}

          {/* No Project Warning */}
          {!activeProject && !loading && employee && (
            <Card className="no-project-warning">
              <div className="warning-content">
                <span className="warning-icon">⚠️</span>

                <div className="warning-text">
                  <h3>Setup Required</h3>
                  <p>
                    Please set up your interview details before starting a
                    practice session.
                  </p>
                </div>

                <Button
                  variant="primary"
                  size="md"
                  onClick={() => setShowProjectSetup(true)}
                >
                  Set Up Now
                </Button>
              </div>
            </Card>
          )}

          <div className="dashboard-grid">
            {/* Chat Interview Card */}
            <Card hover glow className="mode-card">
              <div className="mode-card-content">
                <div className="mode-icon mode-icon-chat">
                  <svg
                    width="48"
                    height="48"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                  >
                    <path
                      d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"
                      strokeWidth="2"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                    />
                  </svg>
                </div>

                <h2 className="mode-title">Chat Interview</h2>

                <p className="mode-description">
                  Text-based interview with AI. Type or use voice input to
                  answer questions.
                </p>

                <ul className="mode-features">
                  <li>✓ Voice-to-text input</li>
                  <li>✓ Code editor for coding questions</li>
                  <li>✓ Detailed feedback</li>
                </ul>

                <Button
                  variant="primary"
                  size="lg"
                  fullWidth
                  onClick={() => startInterview('chat')}
                  disabled={loading || !employee || !activeProject}
                >
                  {loading
                    ? 'Starting...'
                    : !activeProject
                      ? '🔒 Setup Required'
                      : 'Start Chat Interview'}
                </Button>
              </div>
            </Card>

            {/* Voice Interview Card */}
            <Card hover glow className="mode-card">
              <div className="mode-card-content">
                <div className="mode-icon mode-icon-voice">
                  <svg
                    width="48"
                    height="48"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                  >
                    <path
                      d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"
                      strokeWidth="2"
                    />
                    <path
                      d="M19 10v2a7 7 0 0 1-14 0v-2"
                      strokeWidth="2"
                      strokeLinecap="round"
                    />
                    <path
                      d="M12 19v4M8 23h8"
                      strokeWidth="2"
                      strokeLinecap="round"
                    />
                  </svg>
                </div>

                <h2 className="mode-title">Voice Interview</h2>

                <p className="mode-description">
                  Real-time voice conversation with AI. Natural interview
                  experience.
                </p>

                <ul className="mode-features">
                  <li>✓ Real-time voice interaction</li>
                  <li>✓ Code editor for coding questions</li>
                  <li>✓ Manual submit when ready</li>
                </ul>

                <Button
                  variant="secondary"
                  size="lg"
                  fullWidth
                  onClick={() => startInterview('voice')}
                  disabled={loading || !employee || !activeProject}
                >
                  {loading
                    ? 'Starting...'
                    : !activeProject
                      ? '🔒 Setup Required'
                      : 'Start Voice Interview'}
                </Button>
              </div>
            </Card>
          </div>
        </div>
      </Container>
    </PageBackground>
  );
};

export default Dashboard;