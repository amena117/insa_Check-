# Answer key (spoilers)

| # | Flaw | Location | Try | Fix |
|---|------|----------|-----|-----|
| 1 | SQL injection (CWE-89) | app/dashboard.py, home() | search: `' UNION SELECT 1,1,username,password_hash,1 FROM users--` | bind `q` as a parameter |
| 2 | Path traversal (CWE-22) | app/dashboard.py, help_file() | `/help?file=../db.py` | `send_from_directory` |
| 3 | Open redirect (CWE-601) | app/auth.py, login() | `/login?next=https://example.com` | allow local paths only |

All three were confirmed at runtime. Bandit 1.9.4 reported #1 only (B608), missing #2 and #3.
Semgrep rules were not run when this was built.
