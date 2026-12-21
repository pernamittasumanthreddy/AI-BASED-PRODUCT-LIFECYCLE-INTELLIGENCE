# Security Policy

## Local Security Controls
- Passwords hashed with Django PBKDF2
- JWT access/refresh tokens with rotation
- Account lockout after 5 consecutive failed logins
- Strict RBAC across 5 operational roles
- CSV upload extension and size limits (5 MB)
- Audit trail recording mutations, auth, retraining, and exports

## Reporting Issues
Do not commit secrets, `.env` files, or production databases. Remove credentials immediately and rotate `DJANGO_SECRET_KEY` if ever exposed.
