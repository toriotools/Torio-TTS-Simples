# Security Policy

## 🔒 Supported Versions

We actively support the following versions of Torio TTS Simple with security updates:

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | ✅ Yes             |
| < 1.0   | ❌ No              |

## 🚨 Reporting a Vulnerability

We take security seriously. If you discover a security vulnerability, please follow these steps:

### 📧 Private Disclosure

**DO NOT** create a public GitHub issue for security vulnerabilities.

Instead, please report security issues privately by:

1. **Email**: Send details to [security@toriotools.com] (if available)
2. **GitHub Security**: Use GitHub's private vulnerability reporting feature
3. **Ko-fi Message**: Contact us privately through [Ko-fi](https://ko-fi.com/toriotools)

### 📋 What to Include

When reporting a vulnerability, please include:

- **Description** of the vulnerability
- **Steps to reproduce** the issue
- **Potential impact** assessment
- **Suggested fix** (if you have one)
- **Your contact information** for follow-up

### ⏱️ Response Timeline

- **Initial Response**: Within 48 hours
- **Assessment**: Within 1 week
- **Fix Development**: Depends on severity
- **Public Disclosure**: After fix is released

## 🛡️ Security Measures

### Current Security Features

- **Input Validation**: All user inputs are validated
- **File System Protection**: Restricted file access
- **Network Security**: Local-only by default
- **Dependency Management**: Regular security updates

### Best Practices for Users

1. **Keep Updated**: Always use the latest version
2. **Network Access**: Only enable network access if needed
3. **File Permissions**: Run with appropriate user permissions
4. **Firewall**: Configure firewall rules if exposing to network
5. **Dependencies**: Keep Python and system dependencies updated

## 🔍 Known Security Considerations

### Local File Access
- The system creates temporary files in the `temp/` directory
- Generated audio files are stored in `output/` directory
- Ensure appropriate file system permissions

### Network Exposure
- Default configuration runs on localhost only
- Network access can be enabled via configuration
- Use reverse proxy (nginx) for production deployments

### Dependencies
- Regular security audits of Python dependencies
- Automated vulnerability scanning via GitHub Actions
- Updates provided for critical security issues

## 🚀 Security Updates

Security updates are released as:
- **Critical**: Immediate patch release
- **High**: Within 1 week
- **Medium**: Next minor release
- **Low**: Next major release

## 🤝 Security Contributors

We appreciate security researchers who help keep our project safe:
- Responsible disclosure is recognized in release notes
- Contributors may be eligible for acknowledgment
- Consider supporting the project via [Ko-fi](https://ko-fi.com/toriotools)

## 📚 Additional Resources

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [Python Security Guidelines](https://python.org/dev/security/)
- [FastAPI Security](https://fastapi.tiangolo.com/tutorial/security/)

---

**Thank you for helping keep Torio TTS Simple secure!** 🔒