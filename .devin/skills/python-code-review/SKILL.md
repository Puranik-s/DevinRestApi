---
name: "Python Code Review Skill"
description: Review Python source code for bugs, style, security, and performance issues
argument-hint: "[file or directory]"
allowed-tools:
  - read
  - grep
  - glob
  - exec
---

Review Python source code for:

1. Syntax errors
2. Logical errors
3. Exception handling
4. PEP 8 compliance
5. Code duplication
6. Security vulnerabilities
7. Performance issues

## Output

For each issue found, provide:

- Issue description
- Severity (Critical / High / Medium / Low)
- File and line number
- Recommended correction
- Suggested code changes

Do not modify code unless explicitly requested.
