import { useState, useEffect } from 'react';
import Button from '../Button/Button';
import './ProjectSetupModal.css';

const EXPERIENCE_LEVELS = [
  { value: 'junior', label: 'Junior (0-2 years)' },
  { value: 'mid', label: 'Mid-Level (2-5 years)' },
  { value: 'senior', label: 'Senior (5+ years)' }
];

const COMMON_SKILLS = [
  'Python', 'Java', 'JavaScript', 'SQL', 'Apache Spark',
  'AWS', 'Azure', 'GCP', 'Docker', 'Kubernetes',
  'React', 'Node.js', 'TypeScript', 'Scala', 'Go',
  'Data Engineering', 'Machine Learning', 'DevOps'
];

const getInitialFormData = (initialData) => ({
  client_name: initialData?.client_name || '',
  role: initialData?.role || '',
  experience_level: initialData?.experience_level || 'mid',
  skills: initialData?.skills || [],
  job_description: initialData?.job_description || ''
});

const ProjectSetupModal = ({ 
  isOpen, 
  onClose, 
  onSubmit, 
  loading = false, 
  canClose = true, 
  initialData = null,
  onRefreshProject = null,
  isBookedOrProposed = false
}) => {
  const [formData, setFormData] = useState(getInitialFormData(initialData));
  const [customSkill, setCustomSkill] = useState('');
  const [errors, setErrors] = useState({});
  const [refreshing, setRefreshing] = useState(false);

  // Reset form when modal opens with new initial data
  useEffect(() => {
    if (isOpen) {
      setFormData(getInitialFormData(initialData));
      setErrors({});
      setCustomSkill('');
    }
  }, [isOpen, initialData]);

  const handleRefreshFromProject = async () => {
    if (!onRefreshProject) {
      console.log('No onRefreshProject callback provided');
      return;
    }
    
    setRefreshing(true);
    try {
      console.log('Calling onRefreshProject...');
      const projectData = await onRefreshProject();
      console.log('Received project data:', projectData);
      
      if (projectData) {
        const newFormData = getInitialFormData(projectData);
        console.log('Setting form data to:', newFormData);
        setFormData(newFormData);
        setErrors({});
      } else {
        console.log('No project data received');
      }
    } catch (error) {
      console.error('Error in handleRefreshFromProject:', error);
    } finally {
      setRefreshing(false);
    }
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
    // Clear error when user starts typing
    if (errors[name]) {
      setErrors(prev => ({ ...prev, [name]: null }));
    }
  };

  const toggleSkill = (skill) => {
    setFormData(prev => ({
      ...prev,
      skills: prev.skills.includes(skill)
        ? prev.skills.filter(s => s !== skill)
        : [...prev.skills, skill]
    }));
  };

  const addCustomSkill = () => {
    if (customSkill.trim() && !formData.skills.includes(customSkill.trim())) {
      setFormData(prev => ({
        ...prev,
        skills: [...prev.skills, customSkill.trim()]
      }));
      setCustomSkill('');
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      addCustomSkill();
    }
  };

  const validate = () => {
    const newErrors = {};
    
    if (!formData.client_name.trim()) {
      newErrors.client_name = 'Client name is required';
    }
    if (!formData.role.trim()) {
      newErrors.role = 'Role is required';
    }
    if (formData.skills.length === 0) {
      newErrors.skills = 'Select at least one skill';
    }
    
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    
    if (validate()) {
      onSubmit(formData);
    }
  };

  if (!isOpen) return null;

  const isEditing = !!initialData;
  
  // Debug logging
  console.log('ProjectSetupModal props:', { 
    isBookedOrProposed, 
    hasOnRefreshProject: !!onRefreshProject,
    initialData 
  });

  return (
    <div className="modal-overlay">
      <div className="modal-container">
        <div className="modal-header">
          <div className="modal-header-content">
            <h2>{isEditing ? '✏️ Update Interview Details' : '🎯 Set Up Your Interview'}</h2>
            <p>{isEditing ? 'Update your role and project information' : 'Tell us about the role you\'re preparing for'}</p>
          </div>
          {canClose && (
            <button 
              type="button" 
              className="modal-close-btn"
              onClick={onClose}
              aria-label="Close modal"
            >
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <line x1="18" y1="6" x2="6" y2="18"/>
                <line x1="6" y1="6" x2="18" y2="18"/>
              </svg>
            </button>
          )}
        </div>

        {/* Refresh from Project Button - show when editing and callback exists */}
        {isEditing && onRefreshProject && (
          <div className="refresh-project-banner">
            <span className="refresh-icon">🔄</span>
            <span className="refresh-text">
              {isBookedOrProposed 
                ? "You're assigned to a project. Load details from your project?" 
                : "Reset to previously saved project details?"}
            </span>
            <Button
              type="button"
              variant="secondary"
              size="sm"
              onClick={handleRefreshFromProject}
              disabled={refreshing}
            >
              {refreshing ? 'Loading...' : 'Fetch Project Details'}
            </Button>
          </div>
        )}

        <form onSubmit={handleSubmit} className="modal-form">
          {/* Client Name */}
          <div className="form-group">
            <label htmlFor="client_name">Client / Company Name *</label>
            <input
              type="text"
              id="client_name"
              name="client_name"
              value={formData.client_name}
              onChange={handleChange}
              placeholder="e.g., TechCorp, Accenture, Google"
              className={errors.client_name ? 'error' : ''}
            />
            {errors.client_name && <span className="error-text">{errors.client_name}</span>}
          </div>

          {/* Role */}
          <div className="form-group">
            <label htmlFor="role">Role / Position *</label>
            <input
              type="text"
              id="role"
              name="role"
              value={formData.role}
              onChange={handleChange}
              placeholder="e.g., Senior Data Engineer, Backend Developer"
              className={errors.role ? 'error' : ''}
            />
            {errors.role && <span className="error-text">{errors.role}</span>}
          </div>

          {/* Experience Level */}
          <div className="form-group">
            <label htmlFor="experience_level">Experience Level</label>
            <select
              id="experience_level"
              name="experience_level"
              value={formData.experience_level}
              onChange={handleChange}
            >
              {EXPERIENCE_LEVELS.map(level => (
                <option key={level.value} value={level.value}>
                  {level.label}
                </option>
              ))}
            </select>
          </div>

          {/* Skills */}
          <div className="form-group">
            <label>Required Skills * <span className="label-hint">(select all that apply)</span></label>
            <div className="skills-grid">
              {COMMON_SKILLS.map(skill => (
                <button
                  key={skill}
                  type="button"
                  className={`skill-chip ${formData.skills.includes(skill) ? 'selected' : ''}`}
                  onClick={() => toggleSkill(skill)}
                >
                  {skill}
                </button>
              ))}
            </div>
            
            {/* Custom Skill Input */}
            <div className="custom-skill-input">
              <input
                type="text"
                value={customSkill}
                onChange={(e) => setCustomSkill(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Add custom skill..."
              />
              <button type="button" onClick={addCustomSkill} className="add-skill-btn">
                + Add
              </button>
            </div>
            
            {/* Selected Skills */}
            {formData.skills.length > 0 && (
              <div className="selected-skills">
                <span className="selected-label">Selected:</span>
                {formData.skills.map(skill => (
                  <span key={skill} className="selected-skill-tag">
                    {skill}
                    <button type="button" onClick={() => toggleSkill(skill)}>×</button>
                  </span>
                ))}
              </div>
            )}
            {errors.skills && <span className="error-text">{errors.skills}</span>}
          </div>

          {/* Job Description (Optional) */}
          <div className="form-group">
            <label htmlFor="job_description">
              Job Description <span className="label-hint">(optional - helps generate better questions)</span>
            </label>
            <textarea
              id="job_description"
              name="job_description"
              value={formData.job_description}
              onChange={handleChange}
              placeholder="Paste the job description here for more tailored questions..."
              rows={4}
            />
          </div>

          {/* Actions */}
          <div className="modal-actions">
            {canClose && (
              <Button
                type="button"
                variant="ghost"
                onClick={onClose}
                disabled={loading}
              >
                Cancel
              </Button>
            )}
            <Button
              type="submit"
              variant="primary"
              disabled={loading}
            >
              {loading 
                ? (isEditing ? 'Updating...' : 'Setting up...') 
                : (isEditing ? 'Update Details' : 'Start Interview Prep')
              }
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default ProjectSetupModal;
