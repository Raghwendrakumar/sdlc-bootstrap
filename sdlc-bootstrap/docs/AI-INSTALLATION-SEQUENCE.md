# AI Installation Sequence - SDLC Framework

**Purpose**: Detailed installation steps for AI  
**Trigger**: When user says "Install SDLC Framework"  
**Version**: 3.1  
**Updated**: 2025-11-05  

---

## 🤖 AI Action Sequence

### When User Requests Installation

**Trigger phrases:**
- "Install SDLC Framework"
- "Bootstrap SDLC Framework"
- "Setup SDLC Governance"
- Similar variations

---

### Step 1: Collect Required Information (4 items)

**Ask user:**

```
PROJECT_NAME: "What's your project name?"
  - Validation: alphanumeric, hyphens, underscores only
  - Example: "my-awesome-project"
  
ORGANIZATION: "Which organization?"
  - Default: "Accenture"
  - Example: "Accenture Platform Team"
  
PROJECT_TYPE: "What project type?"
  - Options: Python/PowerShell/Mixed/Other
  - Default: Mixed
  - Example: "Python"
  
USER_NICKNAME: "How would you like to be called?"
  - Default: "Developer"
  - Examples: "Tom", "Dev", "Architect"
  - Purpose: Personal touch in messages
```

---

### Step 2: Get Current Date

**Commands:**

```powershell
# PowerShell
BOOTSTRAP_DATE = Get-Date -Format "yyyy-MM-dd"
```

```bash
# Unix/Mac
BOOTSTRAP_DATE = date +%Y-%m-%d
```

**Result**: Current date in YYYY-MM-DD format (e.g., "2025-11-05")

---

### Step 3: Load Bootstrap Instructions

**Read file:**
```
bootstrap-copilot/templates/CREATION-INSTRUCTIONS.md
```

**Contains:**
- Complete specifications for all files to create
- Content for each file
- Placeholder system
- Validation rules

**Important**: bootstrap-copilot folder must be accessible during installation

---

### Step 4: Create Directory Structure

**Create these directories:**

```
.github/
  copilot/
    core/
    languages/
    tools/
    security/
    governance/
requirements/
scripts/
tests/
  governance/
  security/
  unit/
  integration/
  fixtures/
docs/
```

---

### Step 5: Install Files

**Using specifications from CREATION-INSTRUCTIONS.md, create:**

**Copilot Modules (6 files):**
- `.github/copilot-instructions.md`
- `.github/copilot/core/policies.md`
- `.github/copilot/languages/python.md` (if PROJECT_TYPE includes Python)
- `.github/copilot/tools/vscode-setup.md`
- `.github/copilot/security/secrets-management.md`
- `.github/copilot/governance/changelog.md`
- `.github/copilot/INDEX.md`

**Requirements (11 files):**
- `requirements/index.md`
- `requirements/functional-spec.md`
- `requirements/nonfunctional-spec.md`
- `requirements/security-controls.md`
- `requirements/testing-requirements.md`
- `requirements/pipeline-requirements.md`
- `requirements/risk-register.md`
- `requirements/assumptions.md`
- `requirements/glossary.md`
- `requirements/traceability.csv`
- ... (project-specific requirements)

**Validation Scripts (4 files):**
- `scripts/validate-governance.py`
- `scripts/validate-encoding.py`
- `scripts/validate-security.py`
- `scripts/traceability-check.py`

**Configuration Files (6 files):**
- `.editorconfig`
- `.gitignore`
- `.gitattributes`
- `README.md`
- `CHANGELOG.md`
- `LICENSE`

---

### Step 6: Replace All Placeholders

**In all created files, replace:**

```
{{PROJECT_NAME}}    → user's project name (e.g., "my-awesome-project")
{{ORGANIZATION}}    → user's organization (e.g., "Accenture")
{{PROJECT_TYPE}}    → Python/PowerShell/Mixed/Other
{{USER_NICKNAME}}   → user's preferred nickname (e.g., "Tom")
{{BOOTSTRAP_DATE}}  → current date (e.g., "2025-11-05")
```

**Examples:**

**Before:**
```markdown
# {{PROJECT_NAME}} - Requirements
Created by {{USER_NICKNAME}} on {{BOOTSTRAP_DATE}}
```

**After:**
```markdown
# my-awesome-project - Requirements
Created by Tom on 2025-11-05
```

---

### Step 7: Validate Installation

**Check all of these:**

#### Directory Validation
- ✅ All directories exist
- ✅ Correct structure
- ✅ No missing folders

#### File Validation
- ✅ All files created
- ✅ No missing files
- ✅ Correct file names

#### Placeholder Validation
- ✅ No {{PLACEHOLDERS}} remain in any file
- ✅ All values replaced correctly
- ✅ User's values used appropriately

#### Encoding Validation
- ✅ UTF-8 encoding (no BOM)
- ✅ LF line endings (not CRLF)
- ✅ Files readable

#### Content Validation
- ✅ Files have content (not empty)
- ✅ Syntax valid (for Python, YAML, etc.)
- ✅ References correct

---

### Step 8: Report to User

**Success message:**

```
✅ Bootstrap complete, {{USER_NICKNAME}}!

Installation Summary:
- Files created: [count]
- Directories created: [count]
- Time taken: [duration]

What was installed:
- SDLC Governance Framework v1.0.0
- Modular copilot instructions (6 modules)
- Requirements templates (11 files)
- Validation scripts (4 files)
- Configuration files (6 files)

Next steps:
1. Read .github/copilot-instructions.md
2. Start with copilot/core/policies.md
3. Configure requirements/ for your project
4. Run: python scripts/validate-governance.py

Optional cleanup:
- Delete bootstrap-copilot folder if no longer needed
- Keep it for reference or future projects

Your project is ready for development!
```

---

## 🔍 Troubleshooting

### Issue: Can't find CREATION-INSTRUCTIONS.md

**Cause**: bootstrap-copilot folder not accessible

**Fix**: 
- Ensure bootstrap-copilot folder is in project directory
- Don't delete it until installation completes
- Check file path: bootstrap-copilot/templates/CREATION-INSTRUCTIONS.md

---

### Issue: Placeholders not replaced

**Cause**: User didn't answer all questions

**Fix**:
- Go back to Step 1
- Ask all 4 questions
- Get all answers before proceeding

---

### Issue: Encoding errors

**Cause**: Wrong encoding or line endings

**Fix**:
- Use UTF-8 without BOM
- Use LF line endings (not CRLF)
- Run: python scripts/validate-encoding.py

---

### Issue: Files missing

**Cause**: CREATION-INSTRUCTIONS.md not read correctly

**Fix**:
- Re-read bootstrap-copilot/templates/CREATION-INSTRUCTIONS.md
- Check all file specifications
- Create all files listed

---

## 📊 Installation Statistics

**Typical installation:**
- Time: 5-10 minutes
- Files created: ~27
- Directories created: ~10
- Placeholders replaced: ~100+
- Validations performed: 5 checks

---

## ✅ Validation Checklist

Before reporting success, verify:

- [ ] All directories exist
- [ ] All files created (check count)
- [ ] No {{PLACEHOLDERS}} remain
- [ ] UTF-8 no BOM encoding
- [ ] LF line endings
- [ ] Files have content
- [ ] Python syntax valid (if applicable)
- [ ] User's values correctly inserted
- [ ] References point to existing files
- [ ] README.md has project name
- [ ] CHANGELOG.md has initial entry

---

## 🎯 Success Criteria

Installation is successful when:

1. ✅ All validation checks pass
2. ✅ User can read .github/copilot-instructions.md
3. ✅ Modules exist in .github/copilot/
4. ✅ Requirements templates ready to customize
5. ✅ Scripts executable
6. ✅ Configuration files valid
7. ✅ No errors reported
8. ✅ User can start development immediately

---

**Reference**: See [CREATION-INSTRUCTIONS.md](CREATION-INSTRUCTIONS.md) for file specifications

**Status**: Use this sequence when user says "Install SDLC Framework"
