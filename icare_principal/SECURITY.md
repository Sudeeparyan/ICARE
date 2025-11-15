# Security Policy

## Reporting a Vulnerability

If you discover a security vulnerability within the ICARE Principal system, please send an email to security@example.com. All security vulnerabilities will be promptly addressed.

## Security Measures

### 1. Agent-to-Agent (A2A) Communication Security

**Message Signing**:
- All A2A messages are signed using Ed25519 digital signatures
- Public/private key pairs are generated using `scripts/gen_keys.py`
- Keys are stored in environment variables (`A2A_PRIVKEY`, `A2A_PUBKEY`)
- Signatures prevent message tampering and impersonation

**Message Authentication**:
- Each message includes a sequence number to prevent replay attacks
- Timestamps are validated against max clock skew (default 250ms)
- Messages older than the threshold are rejected

**Key Management**:
```bash
# Generate new key pair
python scripts/gen_keys.py

# Store in .env file
A2A_PRIVKEY=<private_key_hex>
A2A_PUBKEY=<public_key_hex>
```

### 2. API Key Protection

**Google ADK API Key**:
- Store in `.env` file, never commit to version control
- Use environment variable `GOOGLE_API_KEY`
- Rotate keys regularly
- Monitor usage for anomalies

**MCP Server Tokens**:
- Separate tokens for each MCP server (filesystem, vectorstore, simulator)
- Store in environment variables
- Use different tokens for dev/staging/production

### 3. Network Security

**Localhost Binding**:
- Agents bind to `127.0.0.1` by default (localhost only)
- For production, use proper network security (firewalls, VPNs)
- Enable TLS/SSL for remote connections

**Port Configuration**:
```yaml
agents:
  principal:
    bind: 127.0.0.1  # Localhost only
    port: 7200
```

### 4. Input Validation

**Schema Validation**:
- All messages validated using Pydantic models
- Type checking prevents injection attacks
- Size limits on message payloads

**Command Validation**:
- Command priority levels enforced
- Timeout constraints validated
- Agent ID ranges checked

### 5. Access Control

**Hierarchical Authorization**:
- Principal agents can only issue commands to Parent agents
- Parent agents can only issue tasks to Child agents
- Child agents can only respond to their Parents

**Agent ID Ranges**:
```
1-99:     Principal agents
100-999:  Parent agents
1000+:    Child agents
```

### 6. Logging and Monitoring

**Security Logging**:
- All authentication failures logged
- Suspicious activity flagged
- Structured logging for security audits

**Log Files**:
- `logs/icare_principal_errors.log` - Error logs
- `logs/hierarchical_agents.log` - Agent communication logs
- Logs rotated with 10MB size limit

### 7. Dependency Security

**Dependency Scanning**:
```bash
# Check for known vulnerabilities
pip audit

# Update dependencies
poetry update
```

**Pinned Versions**:
- All dependencies pinned in `pyproject.toml`
- Regular updates for security patches

### 8. Configuration Security

**Sensitive Configuration**:
- Never commit `.env` files to version control
- Use `.env.example` for templates
- Validate configuration at startup

**Example `.env.example`**:
```properties
GOOGLE_API_KEY=your_key_here
A2A_PRIVKEY=your_private_key_hex
A2A_PUBKEY=your_public_key_hex
MCP_FS_TOKEN=filesystem_token
MCP_VS_TOKEN=vectorstore_token
MCP_SIM_TOKEN=simulator_token
```

### 9. Error Handling

**Safe Error Messages**:
- Don't expose internal details in error messages
- Log detailed errors internally
- Return sanitized errors to users

**Graceful Degradation**:
- System continues operation with reduced functionality
- Circuit breakers prevent cascading failures
- Emergency mode for critical situations

### 10. Testing Security

**Security Tests**:
- Message signature verification tests
- Authentication failure handling tests
- Input validation tests
- Access control tests

```bash
# Run security tests
pytest tests/security/ -v
```

## Best Practices

### For Developers

1. **Never commit secrets** to version control
2. **Use environment variables** for sensitive data
3. **Validate all inputs** using Pydantic schemas
4. **Sign all A2A messages** with Ed25519
5. **Rotate keys regularly** (every 90 days)
6. **Monitor logs** for suspicious activity
7. **Update dependencies** for security patches
8. **Test security measures** with unit tests

### For Deployers

1. **Use separate environments** for dev/staging/prod
2. **Generate unique keys** for each environment
3. **Enable TLS/SSL** for network communication
4. **Configure firewalls** properly
5. **Monitor system health** continuously
6. **Backup encryption keys** securely
7. **Audit logs regularly** for security events
8. **Document security procedures**

### For Users

1. **Keep API keys confidential**
2. **Report security issues** immediately
3. **Update to latest versions** promptly
4. **Review logs** for anomalies
5. **Follow security guidelines** in documentation

## Security Checklist

- [ ] API keys stored in `.env` (not committed)
- [ ] A2A keys generated with `gen_keys.py`
- [ ] Message signing enabled in `configs/a2a.yaml`
- [ ] Agents bind to localhost or secured network
- [ ] Input validation using Pydantic schemas
- [ ] Logging configured and monitored
- [ ] Dependencies updated and scanned
- [ ] Security tests passing
- [ ] Error handling tested
- [ ] Access control enforced

## Compliance

The ICARE Principal system follows security best practices:

- **OWASP Top 10** - Web application security
- **CWE Top 25** - Software weakness mitigation
- **NIST Cybersecurity Framework** - Risk management
- **ISO/SAE 21434** - Automotive cybersecurity (relevant for autonomous driving)

## Contact

For security concerns, contact:
- Email: security@example.com
- GitHub Security Advisories: [Create Advisory](https://github.com/your-repo/security/advisories/new)

## Updates

This security policy is reviewed and updated quarterly. Last update: November 2025.
