# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 3.x.x   | :white_check_mark: |
| 2.x.x   | :x:                |
| 1.x.x   | :x:                |

## Reporting a Vulnerability

If you discover a security vulnerability, please follow these steps:

### 1. Do Not Publicly Disclose

Please do not create a public GitHub issue for security vulnerabilities.

### 2. Report Privately

Send an email to: <security@duplicate-detector.com> (or your contact email)

Include:

- Description of the vulnerability
- Steps to reproduce
- Potential impact
- Suggested fix (if available)

### 3. Response Timeline

- **24 hours**: Initial acknowledgment
- **7 days**: Preliminary assessment
- **30 days**: Fix development and testing
- **45 days**: Public disclosure (coordinated)

## Security Best Practices

### For Users

1. **Keep Updated**
   - Always use the latest version
   - Subscribe to security advisories
   - Enable automatic updates if available

2. **Configuration Security**
   - Never commit sensitive credentials
   - Use environment variables for secrets
   - Restrict file permissions on config files

3. **Network Security**
   - Use HTTPS for remote operations
   - Validate SSL certificates
   - Configure proxy settings properly

### For Developers

1. **Code Security**
   - Input validation on all user data
   - Sanitize file paths to prevent traversal
   - Use parameterized queries (if applicable)
   - Avoid eval() and exec()

2. **Dependency Security**
   - Regularly update dependencies
   - Review dependency security advisories
   - Use `pip audit` to scan for vulnerabilities

3. **Authentication & Authorization**
   - Use strong authentication methods
   - Implement proper access controls
   - Log security-relevant events

## Known Security Considerations

### File System Access

This application requires file system access to scan and analyze files:

- **Read Access**: Required to hash files and detect duplicates
- **Write Access**: Optional, only for deletion operations
- **Traversal Protection**: Path sanitization implemented to prevent directory traversal attacks

### Hash Collisions

- Cryptographic hashes (SHA-256, BLAKE3) provide collision resistance
- Non-cryptographic hashes (xxHash, MD5) may have collisions but are suitable for duplicate detection
- Critical applications should use SHA-256 or BLAKE3

### Resource Exhaustion

- Large file scanning may consume significant memory and CPU
- GPU acceleration may be vulnerable to GPU-based attacks
- Implement appropriate resource limits in production

### Privacy

- File hashes do not contain file content
- File paths may contain sensitive information
- Consider hash-only mode for privacy-sensitive environments

## Security Updates

Security updates are released as:

- **Patch releases** (3.0.x) - For minor security issues
- **Minor releases** (3.x.0) - For moderate security issues
- **Major releases** (x.0.0) - For breaking security changes

## Third-Party Dependencies

Security of third-party dependencies:

- Python standard library: Maintained by Python Security Team
- xxHash: Reviewed, battle-tested
- BLAKE3: Cryptographically secure
- PyYAML: Use safe_load() to prevent code execution

## Vulnerability Disclosure Policy

We follow responsible disclosure:

1. Security researchers report vulnerabilities privately
2. We acknowledge and validate the report
3. We develop and test a fix
4. We coordinate public disclosure
5. We credit the reporter (if desired)

## Security Contact

- Email: <security@duplicate-detector.com>
- GPG Key: [Your GPG key fingerprint]
- Response Time: 24 hours

---

Last Updated: January 7, 2026
