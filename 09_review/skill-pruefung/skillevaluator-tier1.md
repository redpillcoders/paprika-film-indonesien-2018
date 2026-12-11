# SkillEvaluator Validation Report

**Status:** ✅ PASSED
**Publication status:** ⚠️ INCOMPLETE
**Profile:** default
**Policy digest:** `sha256:64a069b8853f7123049a675d6853ef8d8b424792bb9a2a5157a73ec312f38ed4`
**Quality config:** packaged, `sha256:8cfcde6986c5657b9722d0faa3b1f7596cb1bda51c1d5412ce166611cb2808b6`, min score 70
**Generated:** December 11, 2026 at 08:21 PM UTC

## Summary

| Metric | Value |
|--------|-------|
| Validator Results | 13 |
| Validators Run | 13 |
| ✅ Passed | 13 |
| ❌ Failed | 0 |
| ⚠️ Incomplete | 0 |
| Total Issues | 24 unique findings (6 medium) / 24 occurrences / 24 raw records; 3 warnings without a finding |
| Duplicate Occurrences Reconciled | 0 |

## Finding Reconciliation

| Finding ID | Severity | Finding | Occurrences | Validators |
|------------|----------|---------|-------------|------------|
| `SEF-6d68dab37ccc357a6814` | MEDIUM | Instructions don't mention 'run&#95;script' | 1 | QUALITY |
| `SEF-b52b5c33ad209ef59152` | MEDIUM | No documented scripts in table format | 1 | QUALITY |
| `SEF-d629e307a51b3763983a` | MEDIUM | Dangerous Code Execution: subprocess.run(&#91;"ffprobe", "-v", "error", "-show&#95;entries", "format=duration", "-of", "csv=p=0", p&#93;, capture&#95;output=True, text=True) | 1 | Security Scan |
| `SEF-d935518c93d4d410b545` | MEDIUM | Dangerous Code Execution: subprocess.run(&#91;"ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "haldclutsrc=level=8", "-frames:v", "1", "-pix&#95;fmt", "rgb48be", str(src)&#93;, check=True) | 1 | Security Scan |
| `SEF-dff500639b4200ab729f` | MEDIUM | Dangerous Code Execution: subprocess.run(&#91;"ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", f"format=gbrpf32le,{o.chain},format=rgb48be", "-frames:v", "1", str(dst)&#93;, capture&#95;output=True, text=True) | 1 | Security Scan |
| `SEF-e1ecb1f994059efd37b7` | MEDIUM | Dangerous Code Execution: subprocess.run(cmd, capture&#95;output=True, text=True) | 1 | Security Scan |
| `SEF-5f67f54bb925d315d2bc` | LOW | make&#95;look&#95;lut.py contains magic numbers | 1 | SCRIPT&#95;LINT |
| `SEF-6da7daaec117e1d5e0aa` | LOW | transition.py contains magic numbers | 1 | SCRIPT&#95;LINT |
| `SEF-7e902cd3289759f17cc4` | LOW | Description very long (recommend 50-150 chars): 293 chars, maximum 200 | 1 | QUALITY |
| `SEF-8ed3461c03a245850e27` | LOW | match&#95;lut.py contains magic numbers | 1 | SCRIPT&#95;LINT |
| ... | | *14 more unique findings* | | |

## Quality Score

| Skill | Score | Grade | Type | Correctness | Discoverability | Reliability | Efficiency |
|-------|-------|-------|------|-------------|-----------------|-------------|------------|
| zeichnung-real-uebergang | 88.0 | B | hybrid | 80.0 | 95.0 | 85.0 | 100.0 |

## Results

### ✅ Schema & Repository Governance
*Validate SKILL.md frontmatter and repository structure*

- [OK] **manifest_exists**: Found skill manifest: SKILL.md
- [OK] **frontmatter_valid**: Valid frontmatter for skill 'zeichnung-real-uebergang'
- [OK] **folder_hierarchy**: Valid general skill structure: skills/zeichnung-real-uebergang/
- [OK] **naming_convention**: Folder name 'zeichnung-real-uebergang' follows kebab-case convention
- [OK] **line_count**: SKILL.md within line limit (86/500)
- [OK] **body_heading**: Body contains a top-level heading
- [OK] **body_recommended_section**: Found recommended section: '## Instructions' (or '## Usage')
- [OK] **body_recommended_section**: Found recommended section: '## Examples'
- [OK] **optional_files**: Found optional supporting files: assets, references, scripts
- [OK] **name_consistency**: Directory name matches frontmatter: 'zeichnung-real-uebergang'

**Non-blocking findings: 1**

| Severity | Issue | Location |
|----------|-------|----------|
| [INFO] INFO | Author has no email address: Paprika Rider / Akos (Projekt Indonesien 2018) | <code>/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md</code> |

<details>
<summary>View Details</summary>

**1. Author has no email address: Paprika Rider / Akos (Projekt Indonesien 2018)**
- File: `/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md`
- Check: `author_without_email`
- Finding ID: `SEF-bc2b03bba077b3492340`
- Occurrence ID: `SEO-0a07d583190c5dcd33d6`
- Content: `author: Paprika Rider / Akos (Projekt Indonesien 2018)`
- Fix: A name is accepted as attribution unless the profile requires a contact address (such as 'registry'); then use 'Name <email@example.com>'

</details>


### ✅ Semantic Version Validation
*Validate optional metadata.version labels and require strict bumps*

- [OK] **version_semver**: Valid semantic version: 1.1.0

### ✅ Security Scan
*Detect security vulnerabilities and PII/secrets*

- [OK] **skillspector**: Security scan completed - 4 advisory finding(s) (no critical/high issues)

**Non-blocking findings: 4**

| Severity | Issue | Location |
|----------|-------|----------|
| [MED] MEDIUM | Dangerous Code Execution: subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "haldclutsrc=level=8", "-frames:v", "1", "-pix_fmt", "rgb48be", str(src)], check=True) | <code>scripts/make_look_lut.py:13</code> |
| [MED] MEDIUM | Dangerous Code Execution: subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", f"format=gbrpf32le,{o.chain},format=rgb48be", "-frames:v", "1", str(dst)],<br>                   capture_output=True, text=True) | <code>scripts/make_look_lut.py:14</code> |
| [MED] MEDIUM | Dangerous Code Execution: subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True) | <code>scripts/transition.py:38</code> |
| [MED] MEDIUM | Dangerous Code Execution: subprocess.run(cmd, capture_output=True, text=True) | <code>scripts/transition.py:67</code> |

<details>
<summary>View Details</summary>

**1. Dangerous Code Execution: subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "haldclutsrc=level=8", "-frames:v", "1", "-pix_fmt", "rgb48be", str(src)], check=True)**
- File: `scripts/make_look_lut.py:13`
- Check: `subprocess module call (AST4)`
- Finding ID: `SEF-d935518c93d4d410b545`
- Occurrence ID: `SEO-6a9247bc24af1a94d572`
- Content: `a = argparse.ArgumentParser(); a.add_argument("out"); a.a...`
- Fix: subprocess module calls execute external commands. Without careful input validation, this enables command injection. Use subprocess.run() with shell=False and an explicit argument list. Validate all inputs and avoid passing user-controlled data to commands.

**2. Dangerous Code Execution: subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", f"format=gbrpf32le,{o.chain},format=rgb48be", "-frames:v", "1", str(dst)],
                   capture_output=True, text=True)**
- File: `scripts/make_look_lut.py:14`
- Check: `subprocess module call (AST4)`
- Finding ID: `SEF-dff500639b4200ab729f`
- Occurrence ID: `SEO-1039d0b715554734247e`
- Content: `a.add_argument("--size", type=int, default=33); o = a.par...`
- Fix: subprocess module calls execute external commands. Without careful input validation, this enables command injection. Use subprocess.run() with shell=False and an explicit argument list. Validate all inputs and avoid passing user-controlled data to commands.

**3. Dangerous Code Execution: subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True)**
- File: `scripts/transition.py:38`
- Check: `subprocess module call (AST4)`
- Finding ID: `SEF-d629e307a51b3763983a`
- Occurrence ID: `SEO-3d36946857292cfd2215`
- Content: `if o.real_out <= o.real_in: sys.exit("--real-out muss grö...`
- Fix: subprocess module calls execute external commands. Without careful input validation, this enables command injection. Use subprocess.run() with shell=False and an explicit argument list. Validate all inputs and avoid passing user-controlled data to commands.

**4. Dangerous Code Execution: subprocess.run(cmd, capture_output=True, text=True)**
- File: `scripts/transition.py:67`
- Check: `subprocess module call (AST4)`
- Finding ID: `SEF-e1ecb1f994059efd37b7`
- Occurrence ID: `SEO-5686abc42560544740ba`
- Content: `f"[d][r]{xf}{finish},format=yuv420p[v]")
cmd = ["ffmpeg",...`
- Fix: subprocess module calls execute external commands. Without careful input validation, this enables command injection. Use subprocess.run() with shell=False and an explicit argument list. Validate all inputs and avoid passing user-controlled data to commands.

</details>


### ✅ PII Scan
*Detect PII and local identifiers*

- [OK] **pii_scan_start**: Scanning 9 files for PII
- [OK] **pii_detection**: No PII detected in 9 files (emails, SSNs, phone numbers, paths)

### ✅ License Compliance
*Validate license compliance for Skills, Rules, and Workflows*

- [OK] **license_compliance**: License compliance scan completed (not detected)

### ✅ Code Risk Analysis
*Static code analysis using Bandit and packaged Semgrep rules*

- [OK] **bandit**: Bandit: No security issues found

### ✅ Secrets Detection
*Detect hardcoded secrets, API keys, and credentials using Gitleaks*

- [OK] **gitleaks**: No secrets detected by Gitleaks

### ✅ Code Integrity & Hygiene
*Validate dead links, dependencies, and static Python test-file discovery*

- [OK] **symlink_boundaries**: No symlinks point outside the skill directory
- [OK] **dead_links_scan**: Checking 4 markdown files for dead links
- [OK] **dead_links**: All relative links valid in 4 markdown file(s)
- [OK] **dependencies**: No dependency files found (requirements.txt, pyproject.toml)
- [OK] **test_discovery**: No standard Python test-file candidates found; target tests were not executed and coverage was not measured. Consider adding tests.

### ✅ Dependency Vulnerability Audit
*Scan dependencies for CVE vulnerabilities using pip-audit and Safety*

- [OK] **dependency_file_discovery**: No dependency files found - vulnerability audit is not applicable

### ✅ Unicode Smuggling Detection
*Detect invisible Unicode characters and ASCII smuggling*

- [OK] **unicode_scan**: No invisible Unicode characters detected in 9 file(s)

### ✅ B QUALITY
*Skill quality scoring across Correctness (35%), Discoverability (25%), Reliability (25%), and Efficiency (15%)*

**Overall: 88.0/100 (Grade: B)** | Skill Type: hybrid

| Dimension | Score | Weight |
|-----------|-------|--------|
| Correctness | 80.0 | 35% |
| Discoverability | 95.0 | 25% |
| Reliability | 85.0 | 25% |
| Efficiency | 100.0 | 15% |

- [OK] **quality_score**: Score: 88.0/100 (Grade: B)

**Non-blocking findings: 5**

| Severity | Issue | Location |
|----------|-------|----------|
| [MED] MEDIUM | No documented scripts in table format | <code>/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md</code> |
| [MED] MEDIUM | Instructions don't mention 'run_script' | <code>/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md</code> |
| [LOW] LOW | Description very long (recommend 50-150 chars): 293 chars, maximum 200 | <code>/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md</code> |
| [LOW] LOW | No mention of error handling or validation | <code>/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md</code> |
| [LOW] LOW | Scripts may lack error handling: make_look_lut.py | <code>/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md</code> |

<details>
<summary>View Details</summary>

**1. No documented scripts in table format**
- File: `/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md`
- Check: `quality_correctness`
- Finding ID: `SEF-b52b5c33ad209ef59152`
- Occurrence ID: `SEO-61eaf568c5c77f9fc4ac`
- Fix: Document the available scripts in a Markdown table

**2. Instructions don't mention 'run_script'**
- File: `/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md`
- Check: `quality_correctness`
- Finding ID: `SEF-6d68dab37ccc357a6814`
- Occurrence ID: `SEO-e2de49d4d9d62f840d64`
- Fix: Add explicit run_script() call examples

**3. Description very long (recommend 50-150 chars): 293 chars, maximum 200**
- File: `/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md`
- Check: `quality_discoverability`
- Finding ID: `SEF-7e902cd3289759f17cc4`
- Occurrence ID: `SEO-a1e9d5a1381d231aeeb2`
- Fix: Keep descriptions concise for progressive disclosure

**4. No mention of error handling or validation**
- File: `/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md`
- Check: `quality_reliability`
- Finding ID: `SEF-9612bbfb3f32d491ac5d`
- Occurrence ID: `SEO-7127a79c14af37b32589`
- Fix: Document expected errors and how to handle them

**5. Scripts may lack error handling: make_look_lut.py**
- File: `/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md`
- Check: `quality_reliability`
- Finding ID: `SEF-f0992ca06874e6623dad`
- Occurrence ID: `SEO-22c45172cbf75dc5887e`
- Fix: Scripts should handle errors explicitly

</details>


### ✅ SCRIPT_LINT
*AST-based code quality checks for skill scripts*

- All checks passed

**Non-blocking findings: 4**

| Severity | Issue | Location |
|----------|-------|----------|
| [LOW] LOW | align_plate.py contains magic numbers | <code>/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/scripts/align_plate.py</code> |
| [LOW] LOW | make_look_lut.py contains magic numbers | <code>/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/scripts/make_look_lut.py</code> |
| [LOW] LOW | match_lut.py contains magic numbers | <code>/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/scripts/match_lut.py</code> |
| [LOW] LOW | transition.py contains magic numbers | <code>/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/scripts/transition.py</code> |

<details>
<summary>View Details</summary>

**1. align_plate.py contains magic numbers**
- File: `/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/scripts/align_plate.py`
- Check: `magic_numbers`
- Finding ID: `SEF-ebe4bfea964396c57748`
- Occurrence ID: `SEO-1732f26fa6d092fcc6fa`
- Fix: Extract magic numbers to named constants

**2. make_look_lut.py contains magic numbers**
- File: `/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/scripts/make_look_lut.py`
- Check: `magic_numbers`
- Finding ID: `SEF-5f67f54bb925d315d2bc`
- Occurrence ID: `SEO-42e66e8156f92a2198f6`
- Fix: Extract magic numbers to named constants

**3. match_lut.py contains magic numbers**
- File: `/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/scripts/match_lut.py`
- Check: `magic_numbers`
- Finding ID: `SEF-8ed3461c03a245850e27`
- Occurrence ID: `SEO-e48c805fc70a39278821`
- Fix: Extract magic numbers to named constants

**4. transition.py contains magic numbers**
- File: `/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/scripts/transition.py`
- Check: `magic_numbers`
- Finding ID: `SEF-6da7daaec117e1d5e0aa`
- Occurrence ID: `SEO-722e5c85e0547597d601`
- Fix: Extract magic numbers to named constants

</details>


### ✅ Harness Compatibility
*Advisory: whether each agent harness loads, degrades or drops the skill*

- [OK] **harness_profile_evaluation**: Completed 7 harness profile evaluation(s) across 1 skill(s).

**Non-blocking findings: 10**

| Severity | Issue | Location |
|----------|-------|----------|
| [INFO] INFO | claude-code: allowed-tools only pre-approves tools, never restricts, and applies only when the skill is invoked through the Skill tool (e.g. /name), not when the model reads the file. With --headless, see CC-ALLOWED-TOOLS-HEADLESS. | <code>/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md</code> |
| [INFO] INFO | codex: allowed-tools is ignored by Codex. | <code>/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md</code> |
| [INFO] INFO | copilot-cli: New skills appear only after &#96;/skills reload&#96; or a restart; edits to existing skills apply at once. | <code>/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md</code> |
| [INFO] INFO | copilot-cli: allowed-tools is ignored in -p (headless) mode; interactive behaviour unverified. | <code>/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md</code> |
| [INFO] INFO | hermes: allowed-tools is ignored by Hermes. | <code>/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md</code> |
| [INFO] INFO | openclaw: allowed-tools is ignored by OpenClaw. | <code>/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md</code> |
| [INFO] INFO | openclaw: 1 files over 64,000 bytes (assets/look_paprika_kino_sonne_v5.cube): OpenClaw's read cap is 16,000-64,000 UTF-8 bytes by model context, so each takes several reads. | <code>/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md</code> |
| [INFO] INFO | opencode: Skill list and text are cached at startup; edits need a restart. | <code>/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md</code> |
| [INFO] INFO | opencode: allowed-tools is ignored by OpenCode. | <code>/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md</code> |
| [INFO] INFO | opencode: 1 files are over 51,200 bytes or 2,000 lines (assets/look_paprika_kino_sonne_v5.cube); OpenCode's read tool returns at most that per call, so the model must page. | <code>/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md</code> |

<details>
<summary>View Details</summary>

**1. claude-code: allowed-tools only pre-approves tools, never restricts, and applies only when the skill is invoked through the Skill tool (e.g. /name), not when the model reads the file. With --headless, see CC-ALLOWED-TOOLS-HEADLESS.**
- File: `/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md`
- Check: `CC-ALLOWED-TOOLS`
- Finding ID: `SEF-a491fddbd29ee4b6bdf1`
- Occurrence ID: `SEO-238f006dd89a226e7aed`
- Fix: Don't rely on allowed-tools to restrict tools; use the harness's permission settings.

**2. codex: allowed-tools is ignored by Codex.**
- File: `/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md`
- Check: `CX-ALLOWED-TOOLS`
- Finding ID: `SEF-0498456e344a658ba70e`
- Occurrence ID: `SEO-ca1d07086f2718f2b54c`
- Fix: Don't rely on allowed-tools to restrict tools; use the harness's permission settings.

**3. copilot-cli: New skills appear only after `/skills reload` or a restart; edits to existing skills apply at once.**
- File: `/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md`
- Check: `CP-RELOAD`
- Finding ID: `SEF-3661379ea9e5c1072875`
- Occurrence ID: `SEO-521464256e16947c790e`

**4. copilot-cli: allowed-tools is ignored in -p (headless) mode; interactive behaviour unverified.**
- File: `/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md`
- Check: `CP-ALLOWED-TOOLS`
- Finding ID: `SEF-8384ed85e117759caec1`
- Occurrence ID: `SEO-7b63de8ce45905389ca2`
- Fix: Don't rely on allowed-tools to restrict tools; use the harness's permission settings.

**5. hermes: allowed-tools is ignored by Hermes.**
- File: `/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md`
- Check: `HM-ALLOWED-TOOLS`
- Finding ID: `SEF-5e6a43e243ce82a1f952`
- Occurrence ID: `SEO-347ee59b184bf7a4042f`
- Fix: Don't rely on allowed-tools to restrict tools; use the harness's permission settings.

**6. openclaw: allowed-tools is ignored by OpenClaw.**
- File: `/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md`
- Check: `OW-ALLOWED-TOOLS`
- Finding ID: `SEF-8729279b989ad060d385`
- Occurrence ID: `SEO-0a5a360acbc0b22acfc9`
- Fix: Don't rely on allowed-tools to restrict tools; use the harness's permission settings.

**7. openclaw: 1 files over 64,000 bytes (assets/look_paprika_kino_sonne_v5.cube): OpenClaw's read cap is 16,000-64,000 UTF-8 bytes by model context, so each takes several reads.**
- File: `/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md`
- Check: `OW-REF-BUDGET`
- Finding ID: `SEF-6aff730a7a6b54ffe3c8`
- Occurrence ID: `SEO-07e9b0daac8e5328c158`
- Fix: Split large reference files into pieces under 16,000 UTF-8 bytes.

**8. opencode: Skill list and text are cached at startup; edits need a restart.**
- File: `/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md`
- Check: `OC-RELOAD`
- Finding ID: `SEF-03e029934351881ba688`
- Occurrence ID: `SEO-0bf430befd7fb6e119c0`

**9. opencode: allowed-tools is ignored by OpenCode.**
- File: `/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md`
- Check: `OC-ALLOWED-TOOLS`
- Finding ID: `SEF-017aa1c770be2947806e`
- Occurrence ID: `SEO-3cb4243dad50d9322f5f`
- Fix: Don't rely on allowed-tools to restrict tools; use the harness's permission settings.

**10. opencode: 1 files are over 51,200 bytes or 2,000 lines (assets/look_paprika_kino_sonne_v5.cube); OpenCode's read tool returns at most that per call, so the model must page.**
- File: `/home/user/paprika-film-indonesien-2018/skills/zeichnung-real-uebergang/SKILL.md`
- Check: `OC-REF-CUT`
- Finding ID: `SEF-e5992b3fc5f4ec336729`
- Occurrence ID: `SEO-b13dc4a80defcfa60b5a`
- Fix: Split large files into pieces under 51,200 bytes and 2,000 lines.

</details>


---
*Generated by SkillEvaluator*