# Cursor / Windsurf / Cline / Continue

- **Cursor**: copy `deutsch-time-fa.mdc` into your project's
  `.muse/rules/` folder. It activates on German clock-time questions.
- **Windsurf**: paste the body of the `.mdc` file (below the frontmatter)
  into `.windsurf/rules/deutsch-time-fa.md`.
- **Cline**: paste the same body into `.muserules/deutsch-time-fa.md`.
- **Continue**: add it as a rule in `.continue/rules/deutsch-time-fa.md`.

All four read the same rule text; the deterministic engine stays at
`skills/deutsch-time-fa/scripts/deutsch_time_fa.py` (stdlib-only Python),
so any agent with shell access can run `say` / `parse` / `check` instead
of converting clock phrases from memory.
