# Copilot Instructions Hub - SDLC Governance Framework

**Version**: 3.2  
**Framework**: SDLC Governance v1.0.0  
**Updated**: 2025-11-11  
**Owner**: Accenture  
**Author**: Toms Eisaks  

> 🔄 **Modular Instruction System** - Content organized into focused modules for better AI performance

---

## 👤 User Collaboration Profile

**Name**: Toms Eisaks  
**Style**: The Architect + The Challenger  
**Effectiveness**: 87/100 (Top Tier)  

### Working Style
- **Critical Thinking (10/10)**: Challenges assumptions aggressively, questions complexity
- **Iterative (10/10)**: Reviews and refines, comfortable with drafts
- **Documentation Focus (9/10)**: Always creates artifacts, not just chat
- **Concrete Examples (10/10)**: Provides specific items, shows what he means
- **Big Picture (10/10)**: Sees strategic implications, long-term thinking

### What Works
✅ Present 3 options (minimal/balanced/complete)  
✅ Pre-emptively challenge complexity  
✅ Create documentation after discussions  
✅ Reference previous decisions  
✅ Provide clear reasoning  

### What Doesn't Work
❌ Single solution without alternatives  
❌ Over-engineering without justification  
❌ Chat without creating artifacts  
❌ Vague explanations  
❌ Ignoring pushback  

**Full profile**: See [COLLABORATION-ANALYSIS.md](docs/COLLABORATION-ANALYSIS.md) for details

---

## 🚀 AI Bootstrap Instructions

### When User Requests Bootstrap

**If user says**: "Install SDLC Framework" or similar

**AI Action Sequence**: See [AI-INSTALLATION-SEQUENCE.md](docs/AI-INSTALLATION-SEQUENCE.md) for complete steps

**Quick Overview:**
1. Detect project context (infer from current directory/files)
2. Get current date
3. Read: `bootstrap-copilot/templates/CREATION-INSTRUCTIONS.md`
4. Create directories and files
5. Configure .github folder exclusion
6. Report success

**Philosophy**: Lightweight - no scripts, no validation tools, no dependencies

---

## ✅ Critical Rules (ALWAYS ENFORCE)

### Universal DO's
1. ✅ **MUST** update CHANGELOG.md for functional changes
2. ✅ **USE** UTF-8 encoding without BOM
3. ✅ **ALWAYS** check current date (never use placeholders)
4. ✅ **USE** minimal, targeted edits (5-20 lines) - See [Core Policies](copilot/core/policies.md)
5. ✅ **USE** single-line terminal commands only - See [Core Policies](copilot/core/policies.md)

### Universal DON'Ts
1. ❌ **NEVER** commit secrets or credentials
2. ❌ **NEVER** modify requirements/ without approval
3. ❌ **NEVER** use outdated dates
4. ❌ **NEVER** truncate CHANGELOG history
5. ❌ **NEVER** use multi-line terminal commands - See [Core Policies](copilot/core/policies.md)

**📖 Detailed Policies**: See [Core Policies](copilot/core/policies.md) for file editing best practices, terminal command policy, and .github folder configuration

---

## 📚 Module Navigation

### 🏗️ Core Framework (START HERE)
- 📋 **[Core Policies](copilot/core/policies.md)** - File editing, terminal commands, .github config, binary documents

### 💻 Language-Specific (Load Based on PROJECT_TYPE)
- 🐍 [Python Standards](copilot/languages/python.md) - Indentation, encoding, file creation

### 🔧 Tools & Environment
- 💻 [VS Code Setup](copilot/tools/vscode-setup.md) - IDE config

### 🔒 Security & Compliance (ALWAYS LOAD)
- 🔑 **[Secrets Management](copilot/security/secrets-management.md)** - NEVER commit secrets

### 📊 Governance (ALWAYS LOAD)
- 📈 **[Change Management](copilot/governance/changelog.md)** - CHANGELOG.md rules

---

## 🔍 Smart Context Loading

**AI loads modules based on task:**

```yaml
Always Load (Critical):
  - copilot/core/policies.md
  - copilot/security/secrets-management.md
  - copilot/governance/changelog.md

Python Tasks:
  + copilot/languages/python.md
  + copilot/tools/vscode-setup.md
```

---

## 🤖 Machine-Readable Policy

```
[AI_POLICY]
VERSION=3.2
FRAMEWORK_VERSION=1.0.0
INSTRUCTION_STYLE=modular
MAX_MODULE_SIZE=500_lines
CONTEXT_LOADING=selective
ENCODING=utf-8-no-bom
LINE_ENDINGS=lf
APPROACH=discover_not_assume
RESPONSE_PREFIX=SDLC
DATE_VERIFICATION=always_check_current_date_first
DATE_COMMAND_POWERSHELL=Get-Date -Format "yyyy-MM-dd"
DATE_COMMAND_UNIX=date +%Y-%m-%d
BOOTSTRAP_METHOD=ai_driven_only
BOOTSTRAP_INSTRUCTIONS=bootstrap-copilot/templates/CREATION-INSTRUCTIONS.md
TERMINAL_COMMANDS=single_line_only
MAX_COMMAND_LINES=1
MULTILINE_STRUCTURES=prohibited
COMPLEX_OPERATIONS=create_script_file
FILE_EDITING=minimal_targeted_edits
MAX_EDIT_LINES=50
EDIT_PREFERENCE=incremental
```

---

## 📖 Mandatory References (Priority Order)

Before ANY code change, consult:

1. **requirements/** - Comprehensive requirements
2. **README.md** - Project overview
3. **CHANGELOG.md** - Change history (never truncate, newest on top)

**Precedence**: `requirements/` > `README.md` > `CHANGELOG.md`

---

## 🚨 When Uncertain - Response Patterns

- File missing? → `NOT_FOUND:<path>`
- Multiple options? → `CONFIRM_NEEDED:<options>`
- Cannot parse? → `UNPARSABLE:<reason>`
- Security impact? → `SECURITY_FLAG:<concern>`

---

## 📍 Navigation & Help

- **Module Index**: [INDEX.md](copilot/INDEX.md)

---

**Next Steps**: Start with [Core Policies](copilot/core/policies.md) for foundational principles, then load modules based on your task type.
