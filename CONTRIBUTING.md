# Contributing to CDRS

We welcome contributions to the Corruption Detection and Recovery Service (CDRS). This guide outlines how to contribute to the project.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How to Contribute](#how-to-contribute)
- [Development Setup](#development-setup)
- [Coding Standards](#coding-standards)
- [Testing](#testing)
- [Documentation](#documentation)
- [Submitting Changes](#submitting-changes)
- [Issue Reporting](#issue-reporting)

## Code of Conduct

Please note that this project is released with a [Contributor Code of Conduct](CODE_OF_CONDUCT.md). By participating in this project you agree to abide by its terms.

## How to Contribute

There are many ways to contribute to CDRS:

- **Report bugs** - Use the issue tracker to report bugs
- **Request features** - Suggest new features or improvements
- **Fix bugs** - Submit pull requests for bug fixes
- **Improve documentation** - Help improve the documentation
- **Answer questions** - Help answer questions in discussions
- **Code reviews** - Review pull requests from other contributors

## Development Setup

### Prerequisites

- Python 3.7 or higher
- Git
- Virtual environment (recommended)

### Setup Instructions

1. **Fork and Clone the Repository**
   ```bash
   # Fork the repository on GitHub, then clone your fork
   git clone https://github.com/your-username/cdrs_standalone.git
   cd cdrs_standalone
   ```

2. **Create a Virtual Environment**
   ```bash
   # Create virtual environment
   python -m venv venv
   
   # Activate virtual environment
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install Development Dependencies**
   ```bash
   # Install development dependencies
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   ```

4. **Run Tests**
   ```bash
   # Run the test suite
   python -m pytest
   
   # Run tests with coverage
   python -m pytest --cov=cdrs_standalone
   ```

5. **Run Linting**
   ```bash
   # Run linting (if configured)
   flake8 cdrs_standalone/
   ```

## Coding Standards

### Python Standards

- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) for code style
- Use meaningful variable and function names
- Write clear, concise docstrings for all public functions and classes
- Use type hints where appropriate
- Keep functions and methods focused and small

### Code Style Examples

```python
# Good: Clear, descriptive names
def detect_file_corruption(file_path: Path) -> bool:
    """Detect corruption in a specific file.
    
    Args:
        file_path: Path to the file to check
        
    Returns:
        True if corruption is detected, False otherwise
    """
    pass

# Bad: Unclear names and no documentation
def check(f):
    pass
```

### Git Commit Standards

- Use clear, descriptive commit messages
- Follow the format: `type: description`
- Examples:
  - `fix: resolve infinite loop in corruption detection`
  - `feat: add hierarchical configuration discovery`
  - `docs: update installation guide`
  - `test: add unit tests for recovery modes`

## Testing

### Test Structure

Tests should be organized in a `tests/` directory with the following structure:

```
tests/
├── __init__.py
├── test_detection.py
├── test_recovery.py
├── test_configuration.py
├── test_integration.py
└── fixtures/
    └── test_files/
```

### Writing Tests

```python
import pytest
from pathlib import Path
from cdrs_standalone import CDRS

def test_corruption_detection(tmp_path):
    """Test basic corruption detection functionality."""
    # Create test files
    test_file = tmp_path / "test.json"
    test_file.write_text('{"valid": "json"}')
    
    # Initialize CDRS
    cdrs = CDRS()
    
    # Test detection
    success, issues = cdrs.detect_corruption(str(tmp_path), "file_system")
    
    # Assert results
    assert success is True
    assert len(issues) == 0

def test_invalid_json_detection(tmp_path):
    """Test detection of invalid JSON files."""
    # Create invalid JSON file
    test_file = tmp_path / "invalid.json"
    test_file.write_text('{"invalid": json}')
    
    # Initialize CDRS
    cdrs = CDRS()
    
    # Test detection
    success, issues = cdrs.detect_corruption(str(tmp_path), "file_system")
    
    # Assert results
    assert success is False
    assert len(issues) > 0
```

### Running Tests

```bash
# Run all tests
python -m pytest

# Run specific test file
python -m pytest tests/test_detection.py

# Run tests with verbose output
python -m pytest -v

# Run tests with coverage
python -m pytest --cov=cdrs_standalone --cov-report=html

# Run specific test function
python -m pytest tests/test_detection.py::test_corruption_detection
```

## Documentation

### Documentation Standards

- Use [Google-style docstrings](https://google.github.io/styleguide/pyguide.html#38-comments-and-docstrings)
- Document all public APIs
- Keep documentation up-to-date with code changes
- Use clear, concise language

### Example Documentation

```python
def repair_corruption(target_dir: str, mode: str = "auto") -> bool:
    """Repair corruption in the target directory.
    
    Args:
        target_dir: Path to the directory to repair
        mode: Repair mode ('auto', 'manual', 'rollback')
        
    Returns:
        True if repair was successful, False otherwise
        
    Raises:
        ValueError: If an invalid repair mode is specified
        OSError: If the target directory cannot be accessed
        
    Examples:
        >>> cdrs = CDRS()
        >>> success = cdrs.repair_corruption("./project", "auto")
        >>> print(f"Repair successful: {success}")
    """
    pass
```

### Building Documentation

```bash
# Build documentation
sphinx-build docs/ docs/_build/

# View documentation
open docs/_build/html/index.html
```

## Submitting Changes

### Pull Request Process

1. **Create a Branch**
   ```bash
   # Create a new branch for your changes
   git checkout -b feature/your-feature-name
   # or
   git checkout -b fix/your-bug-fix
   ```

2. **Make Changes**
   - Implement your changes
   - Add tests for new functionality
   - Update documentation as needed

3. **Run Tests and Linting**
   ```bash
   # Run tests
   python -m pytest
   
   # Run linting
   flake8 cdrs_standalone/
   ```

4. **Commit Changes**
   ```bash
   # Add files
   git add .
   
   # Commit with clear message
   git commit -m "feat: add new detection algorithm"
   ```

5. **Push to Your Fork**
   ```bash
   # Push to your fork
   git push origin feature/your-feature-name
   ```

6. **Create Pull Request**
   - Go to GitHub and create a pull request
   - Fill out the pull request template
   - Describe your changes clearly
   - Reference any related issues

### Pull Request Template

```markdown
## Summary
Brief description of the changes

## Test plan
- [ ] Test case 1
- [ ] Test case 2
- [ ] Documentation updated

## Documentation
- [ ] Documentation updated
- [ ] No documentation changes needed

## Type of change
- [ ] Bug fix (non-breaking change which fixes an issue)
- [ ] New feature (non-breaking change which adds functionality)
- [ ] Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] Documentation update

## Checklist
- [ ] My code follows the style guidelines of this project
- [ ] I have performed a self-review of my own code
- [ ] I have commented my code, particularly in hard-to-understand areas
- [ ] I have made corresponding changes to the documentation
- [ ] My changes generate no new warnings
- [ ] I have added tests that prove my fix is effective or that my feature works
- [ ] New and existing unit tests pass locally with my changes
```

## Issue Reporting

### Before Reporting an Issue

1. **Check Existing Issues**
   - Search for similar issues before creating a new one
   - Check if the issue has already been resolved

2. **Check Documentation**
   - Review the documentation for solutions
   - Check the troubleshooting section

### How to Report an Issue

1. **Use the Issue Template**
   - GitHub provides templates for bugs and feature requests
   - Fill out all required fields

2. **Provide Clear Information**
   - Describe the problem clearly
   - Include steps to reproduce
   - Provide expected vs. actual behavior
   - Include relevant logs or error messages

3. **Include Environment Information**
   - Python version
   - Operating system
   - CDRS version
   - Relevant configuration

### Bug Report Template

```markdown
**Describe the bug**
A clear and concise description of what the bug is.

**To Reproduce**
Steps to reproduce the behavior:
1. Go to '...'
2. Run command '...'
3. See error

**Expected behavior**
A clear and concise description of what you expected to happen.

**Screenshots**
If applicable, add screenshots to help explain your problem.

**Environment info**
- OS: [e.g. Windows 10, macOS 12.0, Ubuntu 20.04]
- Python version: [e.g. 3.9.7]
- CDRS version: [e.g. 1.0.0]
- Configuration: [if applicable]

**Additional context**
Add any other context about the problem here.
```

### Feature Request Template

```markdown
**Is your feature request related to a problem? Please describe.**
A clear and concise description of what the problem is. Ex. I'm always frustrated when [...]

**Describe the solution you'd like**
A clear and concise description of what you want to happen.

**Describe alternatives you've considered**
A clear and concise description of any alternative solutions or features you've considered.

**Additional context**
Add any other context or screenshots about the feature request here.
```

## Development Workflow

### Feature Development

1. **Research and Planning**
   - Understand the problem
   - Research existing solutions
   - Plan the implementation approach

2. **Implementation**
   - Write tests first (TDD approach when possible)
   - Implement the feature
   - Ensure all tests pass

3. **Documentation**
   - Update relevant documentation
   - Add examples if needed

4. **Review and Refine**
   - Self-review the implementation
   - Address any code quality issues
   - Prepare for pull request

### Bug Fix Development

1. **Reproduce the Bug**
   - Create a minimal reproduction case
   - Understand the root cause

2. **Write a Test**
   - Create a test that reproduces the bug
   - Ensure the test fails before the fix

3. **Implement the Fix**
   - Fix the bug
   - Ensure the test now passes

4. **Verify the Fix**
   - Run the full test suite
   - Test edge cases
   - Ensure no regressions

## Getting Help

### Resources

- **Documentation**: Check the README and docs directory
- **Issues**: Search existing issues for solutions
- **Discussions**: Join GitHub Discussions for questions
- **Code Comments**: Review code comments for implementation details

### Communication

- **Be respectful** in all communications
- **Provide context** when asking questions
- **Be patient** - maintainers are volunteers
- **Help others** when you can

## Recognition

Contributors will be recognized in:
- Release notes
- README file (if significant contributions)
- Special recognition for major contributions

## Questions?

If you have questions about contributing, please:
- Check the documentation first
- Search existing issues and discussions
- Ask in GitHub Discussions
- Contact the maintainers via email (if provided)

Thank you for contributing to CDRS! 🎉