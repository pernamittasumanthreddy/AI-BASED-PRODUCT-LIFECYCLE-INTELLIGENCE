# Contributing

Thank you for contributing to **AI-Based Product Lifecycle Intelligence**.

## Core Rules
1. **Offline-First / Zero External APIs:** Do not introduce remote AI APIs, CDN fonts, or external image URLs.
2. **No Fake Metrics:** ML metrics and sustainability estimates must remain transparently calculated and labeled.
3. **Branch & PR Workflow:** Open focused feature branches off `main` and include tests covering new behavior.

## Verification Before Opening a PR
```bash
cd backend && pytest
cd frontend && npm test && npm run build
```
