# Contributing to AutoML Platform

Thank you for your interest in contributing to the AutoML Platform! This document provides guidelines and instructions for contributing.

## Code of Conduct

By participating in this project, you agree to maintain a respectful and inclusive environment for everyone.

## How to Contribute

### Reporting Bugs

1. Check if the bug has already been reported in [Issues](https://github.com/your-username/automl-platform/issues)
2. If not, create a new issue with:
   - Clear title and description
   - Steps to reproduce
   - Expected vs actual behavior
   - Screenshots if applicable
   - Environment details (OS, Python version, etc.)

### Suggesting Features

1. Check if the feature has been suggested in [Issues](https://github.com/your-username/automl-platform/issues)
2. Create a new issue with:
   - Clear description of the feature
   - Use cases and benefits
   - Possible implementation approach

### Pull Requests

1. **Fork the repository**
   ```bash
   git clone https://github.com/your-username/automl-platform.git
   cd automl-platform
   ```

2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes**
   - Follow the coding standards (see below)
   - Write tests for new features
   - Update documentation

4. **Test your changes**
   ```bash
   make test
   make lint
   ```

5. **Commit your changes**
   ```bash
   git add .
   git commit -m "feat: add amazing feature"
   ```

   Follow [Conventional Commits](https://www.conventionalcommits.org/):
   - `feat:` - New feature
   - `fix:` - Bug fix
   - `docs:` - Documentation changes
   - `style:` - Code style changes (formatting, etc.)
   - `refactor:` - Code refactoring
   - `test:` - Adding or updating tests
   - `chore:` - Maintenance tasks

6. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Create a Pull Request**
   - Go to the original repository
   - Click "New Pull Request"
   - Select your branch
   - Fill in the PR template
   - Link related issues

## Development Setup

### Prerequisites

- Python 3.10+
- Node.js 20+
- Docker Desktop
- Git

### Setup

```bash
# Clone your fork
git clone https://github.com/your-username/automl-platform.git
cd automl-platform

# Add upstream remote
git remote add upstream https://github.com/original-username/automl-platform.git

# Install dependencies
make install

# Start services
make start

# Run tests
make test
```

## Coding Standards

### Python (Backend)

- Follow [PEP 8](https://pep8.org/)
- Use type hints
- Write docstrings for functions and classes
- Maximum line length: 100 characters
- Use Black for formatting
- Use Ruff for linting
- Use MyPy for type checking

```python
def process_data(data: pd.DataFrame, target: str) -> pd.DataFrame:
    """
    Process the input data.
    
    Args:
        data: Input DataFrame
        target: Target column name
    
    Returns:
        Processed DataFrame
    """
    # Implementation
    return processed_data
```

### TypeScript (Frontend)

- Follow [TypeScript Style Guide](https://google.github.io/styleguide/tsguide.html)
- Use functional components with hooks
- Use TypeScript for all files
- Write prop types for components
- Use ESLint for linting

```typescript
interface Props {
  title: string;
  onSubmit: (data: FormData) => void;
}

export const MyComponent: React.FC<Props> = ({ title, onSubmit }) => {
  // Implementation
  return <div>{title}</div>;
};
```

### Git Commit Messages

- Use present tense ("Add feature" not "Added feature")
- Use imperative mood ("Move cursor to..." not "Moves cursor to...")
- Limit first line to 72 characters
- Reference issues and pull requests

```
feat: add dataset upload functionality

- Add file upload component
- Implement backend endpoint
- Add validation
- Update documentation

Closes #123
```

## Testing

### Backend Tests

```bash
# Run all tests
cd backend
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific test
pytest tests/test_agents.py::test_problem_statement_agent
```

### Frontend Tests

```bash
# Run all tests
cd frontend
npm test

# Run with coverage
npm test -- --coverage

# Run specific test
npm test -- MyComponent.test.tsx
```

## Documentation

- Update README.md for user-facing changes
- Update docstrings for code changes
- Add comments for complex logic
- Update API documentation
- Create/update guides in docs/ folder

## Review Process

1. **Automated Checks**
   - CI/CD pipeline runs automatically
   - All tests must pass
   - Code must pass linting
   - Coverage must not decrease

2. **Code Review**
   - At least one maintainer must approve
   - Address all review comments
   - Keep PR focused and small

3. **Merge**
   - Squash and merge for feature branches
   - Rebase for bug fixes
   - Delete branch after merge

## Project Structure

```
automl-platform/
├── backend/
│   ├── src/
│   │   ├── agents/          # Add new agents here
│   │   ├── api/             # Add new endpoints here
│   │   ├── services/        # Add new services here
│   │   └── utils/           # Add utilities here
│   └── tests/               # Add tests here
├── frontend/
│   ├── src/
│   │   ├── components/      # Add components here
│   │   ├── pages/           # Add pages here
│   │   └── services/        # Add services here
└── docs/                    # Add documentation here
```

## Adding New Features

### Adding a New Agent

1. Create agent file in `backend/src/agents/`
2. Inherit from `BaseAgent`
3. Implement `execute()` method
4. Add to workflow in `orchestrator/workflow.py`
5. Write tests
6. Update documentation

### Adding a New API Endpoint

1. Create route in `backend/src/api/routes/`
2. Add to main router in `api/main.py`
3. Add request/response models in `models/schemas.py`
4. Write tests
5. Update API documentation

### Adding a New Frontend Page

1. Create page in `frontend/src/pages/`
2. Add route in `App.tsx`
3. Create necessary components
4. Add API integration
5. Write tests
6. Update navigation

## Questions?

- Open a [Discussion](https://github.com/your-username/automl-platform/discussions)
- Join our community chat
- Email: support@automl-platform.com

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to AutoML Platform! 🎉
