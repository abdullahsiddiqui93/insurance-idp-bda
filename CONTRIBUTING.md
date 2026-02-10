# Contributing to Insurance IDP - BDA

Thank you for your interest in contributing! This document provides guidelines for contributing to this project.

## Code of Conduct

This project adheres to a code of conduct. By participating, you are expected to uphold this code.

## How to Contribute

### Reporting Bugs

Before creating bug reports, please check existing issues. When creating a bug report, include:

- Clear description of the issue
- Steps to reproduce
- Expected vs actual behavior
- Environment details (AWS region, Python version, etc.)
- Relevant logs or error messages

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When creating an enhancement suggestion, include:

- Clear description of the enhancement
- Use case and benefits
- Possible implementation approach
- Any alternatives considered

### Pull Requests

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests if applicable
5. Update documentation
6. Commit your changes (`git commit -m 'Add amazing feature'`)
7. Push to the branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

### Pull Request Guidelines

- Follow existing code style
- Update documentation for any changed functionality
- Add tests for new features
- Ensure all tests pass
- Keep PRs focused on a single feature/fix
- Write clear commit messages

## Development Setup

```bash
# Clone your fork
git clone https://github.com/yourusername/insurance-idp-bda.git
cd insurance-idp-bda

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env with your test AWS credentials
```

## Testing

```bash
# Test with sample document
python process_claim.py --file sample_claim.txt

# Deploy to test environment
python deploy.py
```

## Documentation

- Update README.md for user-facing changes
- Update relevant documentation files
- Add comments for complex code
- Update ARCHITECTURE_DECISIONS.md for architectural changes

## Questions?

Feel free to open an issue for questions or discussions.

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
