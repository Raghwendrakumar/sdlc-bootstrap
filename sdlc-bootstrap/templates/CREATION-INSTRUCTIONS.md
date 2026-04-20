# SDLC Framework - Creation Instructions for AI

**Purpose**: Instructions for AI to create all framework files  
**Version**: 3.2  
**Updated**: 2025-11-11  
**Used By**: AI during "Install SDLC Framework" command  
**Philosophy**: Lightweight - no questionnaires, no validation scripts, no dependencies

---

## 🎯 What AI Creates

When user says **"Install SDLC Framework"**, AI creates complete project structure from these instructions.

**AI automatically:**
- Detects project context from directory name and existing files
- Uses sensible defaults for placeholders
- Creates only essential files (no validation scripts)
- Configures .github folder exclusion
- Reports what was created

---

## 📂 Directory Structure to Create

```
project/
├── .github/
│   ├── copilot-instructions.md
│   └── copilot/
│       ├── core/
│       │   └── policies.md
│       ├── languages/
│       │   └── python.md (if Python detected)
│       ├── tools/
│       │   └── vscode-setup.md
│       ├── security/
│       │   └── secrets-management.md
│       └── governance/
│           └── changelog.md
├── requirements/
│   ├── index.md
│   ├── functional-spec.md
│   ├── nonfunctional-spec.md
│   ├── security-controls.md
│   └── testing-requirements.md
├── docs/
├── .editorconfig
├── .gitignore
├── .gitattributes
├── README.md
├── CHANGELOG.md
└── LICENSE
```

**Note**: No `scripts/` folder - keeping it lightweight!

---

## 🔧 Placeholder Strategy

**AI automatically infers:**

```
{{PROJECT_NAME}}    → From directory name or git repo name
{{ORGANIZATION}}    → "Your Organization" (user can edit later)
{{PROJECT_TYPE}}    → Detect from files (.py → Python, .ps1 → PowerShell, etc.)
{{BOOTSTRAP_DATE}}  → Current date (YYYY-MM-DD)
```

**No user input required** - AI figures it out!

---

## 📋 File Content Specifications

### 1. .github/copilot-instructions.md

**Use the template from bootstrap-copilot/copilot-instructions.md with placeholders replaced**

---

### 2. .github/copilot/core/policies.md

**Purpose**: Core policies including file editing, terminal commands, and configuration

**Content**:
```markdown
# Core Policies - {{PROJECT_NAME}}

**Created**: {{BOOTSTRAP_DATE}}  
**Version**: 3.2  

---

## DISCOVER_NOT_ASSUME Principle

Always ask questions before making assumptions.

### Questions to Ask
- "What's the goal?"
- "What are the constraints?"
- "What does success look like?"
- "Why this approach?"

---

## Hallucination Guards

- Verify file existence before referencing
- Confirm user intent before large changes
- Check current state before modifying
- Validate assumptions with user

---

## Response Patterns

- File missing? → NOT_FOUND:<path>
- Multiple options? → CONFIRM_NEEDED:<options>
- Cannot parse? → UNPARSABLE:<reason>
- Security concern? → SECURITY_FLAG:<concern>

---

## 📝 File Editing Best Practices

### Core Principle
**USE MINIMAL, TARGETED EDITS - NOT FULL FILE REPLACEMENTS**

The edit_file tool is context-aware and understands changes with minimal hints. Always prefer small, precise edits over large replacements.

### Anti-Patterns (Avoid)
- ❌ Full file replacement (300+ lines)
- ❌ Large block deletions (100+ lines)
- ❌ Complex heredoc edits
- ❌ Creating duplicate config files

### Best Practices
- ✅ Single-line or small block changes (5-20 lines)
- ✅ Use section headers as anchors
- ✅ Incremental changes (multiple small edits)
- ✅ Comment-based deletion markers

### Size Guidelines

| Edit Type | Max Lines | Success Rate | Recommendation |
|-----------|-----------|--------------|----------------|
| Single value | 1 | 99% | ✅ Always use |
| Small block | 5-20 | 95% | ✅ Preferred |
| Medium block | 20-50 | 80% | ⚠️ Use with clear anchors |
| Large block | 50-100 | 60% | ⚠️ Split into smaller edits |
| Full section | 100+ | 30% | ❌ Avoid - use incremental |
| Entire file | 200+ | 10% | ❌ Never - provide manual instructions |

### Decision Tree
- Simple change (1-5 lines)? → Use edit_file with minimal context
- Medium change (5-20 lines)? → Use section anchor
- Large change (20-100 lines)? → Split into smaller edits
- Massive change (100+ lines)? → Provide manual instructions

---

## 🚨 CRITICAL: Terminal Command Policy

### Policy Statement
**All terminal commands MUST be simple, single-line commands without multi-line structures.**

Multi-line commands cause terminal hangs with continuation prompts (>>), requiring manual intervention.

### Prohibited Patterns
- ❌ Multi-line try-catch-finally blocks
- ❌ Multi-line if-else statements
- ❌ Complex piped commands with line breaks
- ❌ Multi-line hash tables or arrays
- ❌ Here-strings with embedded commands

### Required Patterns
- ✅ Single-line commands
- ✅ Semicolon-separated commands (if multiple needed)
- ✅ Create script files for complex operations

### Complexity Guidelines
- **Simple (PREFERRED)**: Single command with 2-3 parameters
- **Moderate (ACCEPTABLE)**: 2-3 piped commands
- **Complex (USE SCRIPT FILE)**: >3 lines or any multi-line structure

### Decision Tree
- Simple (1 line)? → Execute directly
- Moderate (2-3 lines)? → Use semicolons
- Complex (>3 lines)? → Create script file

---

## 🔧 .github Folder Configuration

### Keep Visible but Don't Commit

The `.github` folder should be visible in your Solution Explorer but NOT committed to your repository.

**Why?**
- ✅ Visible: You can see and access files
- ✅ Not committed: Framework stays in bootstrap, not your project
- ✅ Solution: Use `.git/info/exclude` instead of `.gitignore`

**Difference:**
- `.gitignore`: Hides files from Solution Explorer ❌
- `.git/info/exclude`: Keeps files visible but untracked ✅

### Setup Commands

**PowerShell:**
```powershell
# Add .github to local exclude (not .gitignore)
Add-Content .git\info\exclude ".github/"

# Verify
Get-Content .git\info\exclude
```

**Unix/Mac:**
```bash
# Add .github to local exclude
echo ".github/" >> .git/info/exclude

# Verify
cat .git/info/exclude
```

### Verification

**Check folder is visible:**
- ✅ You can see `.github` in Solution Explorer
- ✅ You can open files in `.github/copilot-instructions.md`

**Check folder won't be committed:**
```powershell
git status
# Should NOT show .github/ as untracked
```

### Why This Approach?

**Problem with .gitignore:**
```
Add .github/ to .gitignore
→ Folder disappears from Solution Explorer
→ User can't see files
→ Can't copy copilot-instructions.md
❌ Bad user experience
```

**Solution with .git/info/exclude:**
```
Add .github/ to .git/info/exclude
→ Folder visible in Solution Explorer
→ User can see and access files
→ Git ignores folder for commits
✅ Perfect user experience
```

### Important Notes

1. **Local only**: `.git/info/exclude` is local, not shared via repository
2. **Each user**: Each user must run the exclude command in their project
3. **Bootstrap handles it**: Bootstrap can add this automatically
4. **Verification**: Always verify with `git status` after setup

---

## 📄 Binary Document Handling (Optional)

**If your project uses**: PPTX, DOCX, XLSX, PDF

### Key Principles
1. Use specialized libraries (python-pptx, python-docx, openpyxl, PyPDF2)
2. Treat as binary in Git (.gitattributes)
3. Validate internal structure
4. Implement PII protection

### .gitattributes Patterns
```gitattributes
*.pptx binary
*.docx binary
*.xlsx binary
*.pdf binary
```

### Security Requirements
- Redact PII in logs
- Secure temporary file handling
- Validate file permissions
- Audit trail for operations

---

Created: {{BOOTSTRAP_DATE}}
```

---

### 3. .github/copilot/languages/python.md

**Only create if Python detected**

```markdown
# Python Standards - {{PROJECT_NAME}}

## Indentation Rules

- ALWAYS use 4-space indentation
- NEVER mix spaces and tabs

## File Creation

- PREFER manual paste (Ctrl+V in IDE)
- Reason: Better indentation control

## Encoding

- UTF-8 without BOM
- LF line endings

## Code Quality

- Follow PEP 8
- Use type hints
- Document functions

Created: {{BOOTSTRAP_DATE}}
```

---

### 4. .github/copilot/tools/vscode-setup.md

```markdown
# VS Code Setup - {{PROJECT_NAME}}

## Editor Settings

- Tab size: 4 spaces
- Insert spaces: true
- Trim trailing whitespace: true
- Insert final newline: true
- Files encoding: utf8
- Files eol: \n (LF)

## Extensions Recommended

- GitLens
- EditorConfig
- Markdown All in One

Created: {{BOOTSTRAP_DATE}}
```

---

### 5. .github/copilot/security/secrets-management.md

```markdown
# Secrets Management - {{PROJECT_NAME}}

## NEVER Commit

- ❌ API keys
- ❌ Passwords
- ❌ Certificates (private)
- ❌ Connection strings
- ❌ Tokens

## USE Instead

- ✅ Environment variables
- ✅ .env files (gitignored)
- ✅ Secret managers

Created: {{BOOTSTRAP_DATE}}
```

---

### 6. .github/copilot/governance/changelog.md

```markdown
# Change Management - {{PROJECT_NAME}}

## CHANGELOG.md Rules

1. ALWAYS update for functional changes
2. NEVER truncate history
3. Keep newest entries on top
4. Format: Keep a Changelog style

## Entry Format

### [Unreleased]

#### Added
- New feature X

#### Changed
- Modified Y

#### Fixed
- Bug Z

Created: {{BOOTSTRAP_DATE}}
```

---

### 7-13. Configuration Files

**Create these with standard content:**
- `.editorconfig` - Standard editor config
- `.gitignore` - Standard ignore rules (Python, Node, etc.)
- `.gitattributes` - Line ending rules
- `README.md` - Project README with {{PROJECT_NAME}}
- `CHANGELOG.md` - Initial changelog entry
- `LICENSE` - Copyright notice with {{ORGANIZATION}}

---

### 14-18. Requirements Files

**Create basic templates:**
- `requirements/index.md` - Requirements index
- `requirements/functional-spec.md` - Functional requirements template
- `requirements/nonfunctional-spec.md` - Non-functional requirements template
- `requirements/security-controls.md` - Security requirements template
- `requirements/testing-requirements.md` - Testing requirements template

**Each with basic structure, {{PLACEHOLDERS}} replaced**

---

## ✅ AI Creation Steps (Simplified)

1. **Detect Context**:
   - Get project name from directory
   - Detect project type from existing files
   - Get current date
   - Use sensible defaults

2. **Read This File**:
   - bootstrap-copilot/templates/CREATION-INSTRUCTIONS.md

3. **Create Structure**:
   - Create all directories
   - Create all files from specifications above

4. **Replace Placeholders**:
   - {{PROJECT_NAME}} → detected name
   - {{ORGANIZATION}} → "Your Organization"
   - {{PROJECT_TYPE}} → detected type or "Mixed"
   - {{BOOTSTRAP_DATE}} → current date

5. **Report**:
   ```
   ✅ SDLC Framework installed!
   
   Project: [name]
   Type: [type]
   Created: [date]
   
   Files created: ~18 files
   
   Next steps:
   1. Read .github/copilot-instructions.md
   2. Edit README.md with your project description
   3. Customize requirements/ for your needs
   4. Update {{ORGANIZATION}} if needed
   ```

---

## 🎯 Key Differences from Traditional Bootstrap

**Traditional** (with questionnaire):
```
1. Ask 4 questions ✗
2. Wait for answers ✗
3. Create files ✓
4. Replace placeholders ✓
```

**Lightweight** (this approach):
```
1. Detect context automatically ✓
2. Create files ✓
3. Use sensible defaults ✓
4. User edits later if needed ✓
```

**Benefits:**
- ✅ No interruption (no questions)
- ✅ Fast (no waiting for input)
- ✅ Smart (AI detects context)
- ✅ Editable (user can change defaults later)

---

## 📊 File Count (Reduced)

**AI Creates:**
- 6 copilot modules
- 5 requirement files (reduced from 11)
- 0 validation scripts (removed)
- 6 configuration files
- **Total: ~18 files** (reduced from 27)

**No longer creates:**
- ❌ scripts/validate-governance.py
- ❌ scripts/validate-encoding.py
- ❌ scripts/validate-security.py
- ❌ scripts/traceability-check.py
- ❌ Extra requirement files

**Philosophy**: Lightweight - only essential files!

---

**Status**: ✅ **LIGHTWEIGHT AND READY**

**AI**: Detect context, create files, use defaults, report success.

**Result**: Complete SDLC Framework without interruptions or dependencies.
