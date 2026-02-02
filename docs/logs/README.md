# Session Logs

This directory contains chronological logs of development sessions, discoveries, and problem-solving processes.

## Purpose

Session logs document:
- Problems encountered and solutions found
- Key learnings and insights
- Configuration changes and their rationale
- Workflow discoveries and optimizations
- Experiments and their results

Unlike code comments or API documentation, these logs capture the **journey** and **context** behind decisions.

## Naming Convention

Files follow the pattern: `NN-YYYY-MM-DD-topic-name.md`

- `NN`: Sequential number (01, 02, 03, etc.)
- `YYYY-MM-DD`: Date of the session
- `topic-name`: Brief kebab-case description

**Examples:**
- `01-2026-01-30-log.md` - Initial workflow setup
- `02-2026-01-31-svg-import-learnings.md` - SVG import investigation
- `03-2026-01-31-dpi-correction.md` - DPI correction implementation

## Structure

Each log should include:

### 1. Title and Date
Clear H1 with date and topic

### 2. Problem/Context
What prompted this session? What problem needed solving?

### 3. Discovery/Investigation
What was learned? What experiments were run?

### 4. Solution/Changes
What was implemented? What files were modified?

### 5. Verification
How was the solution validated?

### 6. Related Files
Links to relevant documentation or code

### 7. Command Reference (if applicable)
Useful commands for reproducing or applying the solution

## Example Template

```markdown
# YYYY-MM-DD: Topic Title

## Problem Discovered

[What was wrong or what question needed answering]

## Investigation

[What was tried, what was learned]

## Solution

[What was implemented, with file references]

### File Changes
- `path/to/file.ext` - What changed and why

## Verification

- ✅ How it was tested
- ✅ What confirms it works

## Related Files

- Reference docs that are relevant

## Command Reference

```sh
# Useful commands here
```

## Notes

[Additional context, caveats, or future considerations]
```

## When to Create a Log

Create a new log when:
- Solving a non-trivial problem
- Discovering important behavior or constraints
- Making significant architectural decisions
- Implementing a workflow or process
- Conducting experiments or performance testing
- Learning something that future maintainers should know

**Don't create logs for:**
- Routine feature additions (use commit messages)
- Minor bug fixes (use commit messages)
- Cosmetic changes

## Relationship to Other Docs

| Document Type | Purpose | Location |
|--------------|---------|----------|
| **Session Logs** | Problem-solving journey, discoveries | `docs/logs/` |
| **Reference Docs** | Technical specifications, constraints | `docs/openscad/`, etc. |
| **CLAUDE.md** | Project context for AI assistant | Root directory |
| **README.md** | Project overview, quick start | Root directory |
| **Commit Messages** | What changed in this commit | Git history |

## Why Keep Logs?

1. **Preserve Context:** Decisions make sense when you remember why they were made
2. **Avoid Repetition:** Don't re-discover the same solutions months later
3. **Share Knowledge:** Help future contributors understand the evolution
4. **Debug Aid:** Reference past investigations when similar issues arise
5. **Learning Record:** Track growth and understanding over time

## Search and Reference

Use grep to search logs:
```sh
# Find all references to DPI
grep -r "DPI" docs/logs/

# Find logs about SVG processing
grep -l "svg-process" docs/logs/*.md

# Search by date
ls docs/logs/*2026-01-31*.md
```

Logs are written in Markdown for readability and searchability.
