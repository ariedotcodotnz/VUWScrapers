# Contributing to VUW Scrapers

Thank you for your interest in contributing to VUW Scrapers! This document provides guidelines for contributing to the project.

## Code of Conduct

- Be respectful and inclusive
- Focus on constructive feedback
- Help maintain a welcoming environment for all contributors

## How to Contribute

### Reporting Bugs

If you find a bug, please open an issue on GitHub with:

1. **Clear title** - Describe the bug concisely
2. **Description** - Explain what happened vs. what you expected
3. **Steps to reproduce** - Provide detailed steps to reproduce the issue
4. **Environment** - Include Python version, OS, and relevant dependencies
5. **Error messages** - Include full error messages and stack traces if applicable

### Suggesting Enhancements

We welcome suggestions for new features or improvements:

1. Check if the feature has already been requested
2. Open an issue with a clear description of the enhancement
3. Explain the use case and benefits
4. Provide examples if applicable

### Pull Requests

1. **Fork the repository**
   ```bash
   git clone https://github.com/ariedotcodotnz/VUWScrapers.git
   cd VUWScrapers
   ```

2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

3. **Make your changes**
   - Write clean, readable code
   - Follow existing code style and conventions
   - Add comments where necessary
   - Update documentation if needed

4. **Test your changes**
   - Test thoroughly with various inputs
   - Ensure existing functionality still works
   - Add test cases if applicable

5. **Commit your changes**
   ```bash
   git add .
   git commit -m "Add feature: description of your changes"
   ```

6. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```

7. **Open a pull request**
   - Provide a clear description of the changes
   - Reference any related issues
   - Explain why the changes are needed

## Development Guidelines

### Code Style

- Follow PEP 8 style guidelines for Python code
- Use meaningful variable and function names
- Keep functions focused and concise
- Add docstrings to functions and classes

### Documentation

- Update README files if you change functionality
- Add code comments for complex logic
- Update usage examples if command-line options change
- Keep documentation clear and concise

### Testing

- Test with various course codes and years
- Check error handling for edge cases
- Verify CSV output format is correct
- Test with different concurrency levels and timeouts

### Performance

- Be mindful of server load - don't make excessive requests
- Use appropriate delays and concurrency limits
- Profile code for performance bottlenecks if making changes to core scraping logic

### Dependencies

- Only add new dependencies if absolutely necessary
- Use well-maintained, stable libraries
- Update requirements.txt if adding dependencies
- Specify minimum version requirements

## Project Structure

When adding new scrapers or features:

```
NewScraper/
├── README.md      # Specific documentation for this scraper
└── main.py        # Main scraper code
```

## Specific Areas for Contribution

### High Priority

- Improved error handling and retry logic
- Better progress reporting and logging
- Additional data validation
- Performance optimizations

### Medium Priority

- Support for additional VUW data sources
- Better documentation and examples
- Automated testing
- Data analysis tools

### Low Priority

- GUI interface
- Database integration
- Scheduling and automation
- Data visualization

## Questions?

If you have questions about contributing:

- Check existing issues and pull requests
- Review the documentation in README files
- Open an issue with your question

## License

By contributing to VUW Scrapers, you agree that your contributions will be licensed under the MIT License.

## Ethical Considerations

When contributing, please remember:

- Respect VUW's servers and infrastructure
- Don't create tools that could be used to overload or abuse VUW systems
- Ensure scrapers are used responsibly and ethically
- Don't contribute features that violate VUW's terms of service

Thank you for contributing to VUW Scrapers!
