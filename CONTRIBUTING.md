# Contributing to AI Interview Platform

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing to the project.

## 🌟 Ways to Contribute

- 🐛 **Report bugs** - Found a bug? Let us know!
- 💡 **Suggest features** - Have an idea? Share it!
- 📝 **Improve documentation** - Help others understand the project
- 🔧 **Submit code** - Fix bugs or add features
- ⭐ **Star the repo** - Show your support!

## 🚀 Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/your-username/ai-interviewer.git
   cd ai-interviewer
   ```
3. **Create a branch** for your changes:
   ```bash
   git checkout -b feature/your-feature-name
   ```
4. **Set up development environment** - Follow README.md

## 📋 Development Guidelines

### Code Style

#### Backend (Python)
- Follow PEP 8 style guide
- Use `black` for formatting: `black app/`
- Use `flake8` for linting: `flake8 app/`
- Use type hints where possible
- Maximum line length: 100 characters

**Example:**
```python
from typing import Optional

async def get_user(user_id: str) -> Optional[User]:
    """
    Retrieve a user by ID.
    
    Args:
        user_id: The unique identifier of the user
        
    Returns:
        User object if found, None otherwise
    """
    return await db.query(User).filter(User.id == user_id).first()
```

#### Frontend (JavaScript/React)
- Follow Airbnb JavaScript Style Guide
- Use ESLint: `npm run lint`
- Use functional components with hooks
- PropTypes or TypeScript for type checking

**Example:**
```jsx
import React from 'react';
import PropTypes from 'prop-types';

const Button = ({ onClick, children, variant = 'primary' }) => {
  return (
    <button 
      className={`btn btn-${variant}`}
      onClick={onClick}
    >
      {children}
    </button>
  );
};

Button.propTypes = {
  onClick: PropTypes.func.isRequired,
  children: PropTypes.node.isRequired,
  variant: PropTypes.oneOf(['primary', 'secondary', 'danger'])
};

export default Button;
```

### Commit Messages

Use **Conventional Commits** format:

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**
```bash
feat(chat): add voice recognition feature
fix(api): resolve session timeout issue
docs(readme): update installation instructions
refactor(agents): simplify question generation logic
```

### Pull Request Process

1. **Update your branch** with the latest main:
   ```bash
   git fetch origin
   git rebase origin/main
   ```

2. **Run tests** (when available):
   ```bash
   # Backend
   pytest
   
   # Frontend
   npm test
   ```

3. **Update documentation** if needed

4. **Create Pull Request**:
   - Use a clear title and description
   - Reference related issues: "Fixes #123"
   - Add screenshots for UI changes
   - List breaking changes if any

5. **Respond to feedback** from reviewers

## 🐛 Reporting Bugs

**Before submitting**, check if the bug has already been reported.

**When reporting**, include:
- Clear, descriptive title
- Steps to reproduce
- Expected behavior
- Actual behavior
- Screenshots if applicable
- Environment details (OS, browser, versions)

**Template:**
```markdown
**Describe the bug**
A clear description of what the bug is.

**To Reproduce**
1. Go to '...'
2. Click on '...'
3. See error

**Expected behavior**
What you expected to happen.

**Screenshots**
If applicable, add screenshots.

**Environment:**
- OS: [e.g., Windows 11]
- Browser: [e.g., Chrome 120]
- Version: [e.g., 1.0.0]
```

## 💡 Suggesting Features

**Before suggesting**, check existing feature requests.

**When suggesting**, include:
- Clear, descriptive title
- Problem you're trying to solve
- Proposed solution
- Alternative solutions considered
- Additional context

## 📝 Documentation

Help improve documentation:
- Fix typos and grammar
- Add code examples
- Clarify confusing sections
- Add missing information
- Translate to other languages

## 🧪 Testing

- Write tests for new features
- Ensure existing tests pass
- Aim for high code coverage

**Backend Testing:**
```python
# tests/test_agents.py
import pytest
from app.agents.question_agent import QuestionAgent

@pytest.mark.asyncio
async def test_question_generation():
    agent = QuestionAgent()
    question = await agent.generate_question(
        topic="Python",
        difficulty="medium"
    )
    assert question is not None
    assert len(question) > 0
```

**Frontend Testing:**
```javascript
// tests/Button.test.jsx
import { render, screen, fireEvent } from '@testing-library/react';
import Button from '../components/ui/Button/Button';

test('button calls onClick when clicked', () => {
  const handleClick = jest.fn();
  render(<Button onClick={handleClick}>Click me</Button>);
  
  fireEvent.click(screen.getByText('Click me'));
  expect(handleClick).toHaveBeenCalledTimes(1);
});
```

## 🎯 Project Structure

Understanding the project structure:

```
backend/app/
├── agents/         # AI agent implementations
├── api/v1/         # API endpoints
├── core/           # Business logic
├── models/         # Database models
├── services/       # External services
└── utils/          # Utility functions

frontend/src/
├── components/     # React components
├── pages/          # Page components
├── services/       # API clients
├── hooks/          # Custom hooks
└── context/        # React context
```

## 🔄 Review Process

1. **Code Review** - Maintainers review your code
2. **Automated Checks** - CI/CD runs tests and linters
3. **Feedback** - Address comments and suggestions
4. **Approval** - Once approved, PR will be merged
5. **Merge** - Your contribution is now part of the project!

## 📜 Code of Conduct

- Be respectful and inclusive
- Welcome newcomers
- Accept constructive criticism
- Focus on what's best for the project
- Show empathy towards others

## ❓ Questions?

- 📖 Check the [README](README.md)
- 🐛 Search [existing issues](https://github.com/yourusername/ai-interviewer/issues)
- 💬 Start a [discussion](https://github.com/yourusername/ai-interviewer/discussions)
- 📧 Email: your-email@example.com

## 📄 License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing! 🎉
