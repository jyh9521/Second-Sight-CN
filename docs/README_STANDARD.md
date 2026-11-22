# Project-Document Voice and README Authoring Standard

The author-voice rules apply to all authored project prose: README files, technical notes, progress records, release notes and issue summaries. The numbered sections below cover README structure and verification.
The README is the shortest reliable entry point for its audience, not a development diary or a copy of every technical document.

## Author voice across project documents

Write from the project author's perspective, as the author's own explanation or working record. Address the actual reader directly; keep assistant-to-user task reports out of the document body.

- Use the author's existing prose when supplied. Otherwise, follow the requested language and tone: plain, direct sentences about what changed, why it was chosen, how to use it and what remains unresolved.
- Use first-person singular naturally for decisions, intentions or personal observations supported by the record. Subjectless Chinese statements and neutral technical descriptions are equally natural; adding “我” to every sentence is not the goal. Use “我们” only when an actual team voice is intended.
- Refer to project decisions directly rather than describing what “the user”, “the owner” or “the author” requested. Use those roles only when they are genuinely relevant facts, such as an installer user, a rights holder or an attributed contribution.
- Prefer concrete facts and reasons over task-completion announcements, generic praise, formal reporting boilerplate or a repeated conclusion after each short section. Let the content determine headings and lists rather than forcing every note into the same report outline.
- Keep decisions, plans and evidence distinct. Author voice does not turn tool output or another tester's feedback into “I tested this”. Preserve actual testers, credits, attribution, required disclosures and verification states; name the source when it matters.
- Keep commands, identifiers, quoted source material and license notices accurate. These voice rules affect project prose, not in-game dialogue or locale-specific punctuation rules.

Illustrative wording only; these examples do not establish project facts:

| Third-party task-report wording | Author-perspective wording |
|---|---|
| 已为用户完成字体替换。 | 已替换字体，覆盖范围见字形检查记录。 |
| 根据用户要求，本项目采用独立语言目录。 | 翻译数据放在独立的语言目录，方便复用工具和添加其他语言。 |
| 建议用户下一步进行实机验收。 | 实机验证尚未完成，接下来检查菜单、字幕和存档。 |
| 用户反馈序章运行正常。 | 测试反馈显示序章运行正常；对应版本和测试者见验收记录。 |

Before saving, read the prose as the project author: it should explain the project or record the work, not report to the author about work done on their behalf. Confirm that the voice edit has not changed who observed a result or promoted an untested claim.

## 1. Establish facts before drafting

Inspect the actual repository, release artifacts, build entry points, dependency files and test evidence.
Identify whether this is a template, research project, playable patch or supported release.
Separate observed facts, untested behavior and planned work. State the target reader: player first for a released patch, developer first for a template/tool.
Use the user's chosen language. Preserve locale-neutral architecture even when the README is written in Chinese.
Do not infer completion from a directory name, a previous chat, a translated-string count or a successful unit test.

## 2. Recommended order

1. **Identity and status:** what it is, target game/platform/locale, current release state, important limitations.
2. **Player quick start:** exact supported inputs, real download location, backup/preconditions and numbered installation/start steps.
3. **Coverage and compatibility:** what is included/excluded/untested, supported builds and runtime environments.
4. **Uninstall/upgrade:** concise tested path and link to recovery details.
5. **Build from source:** prerequisites, working directory, minimal verified commands and expected output.
6. **Contribute:** translation/data entry point, tests and issue-report fields.
7. **Technical navigation:** a small map to the owning documents rather than repeated instructions.
8. **Licensing and credits:** actual license split, source/input boundaries and upstream acknowledgements.

For a baseline, replace player download/install sections with adoption and reference-check instructions; do not invent a release.
Omit irrelevant sections. Keep crucial limitations near the affected quick-start step instead of burying them at the end.

## 3. Claims, commands and links

- Game support/completion claims map to [acceptance evidence](ACCEPTANCE.md). For template/tool claims, use the actual document checks, synthetic tests and tool commands; do not invent game G0-G4 evidence.
- Distinguish implemented, tested and planned functionality; avoid vague “fully supports” claims.
- Put each copyable command in a code block with shell/working directory/prerequisites stated.
- Execute included commands in a clean/disposable environment where practical; record the candidate, prerequisites, shell, working directory, command/input, stdout/stderr, exit status and expected output. Destructive/install/publish commands are demonstrated in disposable fixtures or documented as unexecuted, not run against live data merely to validate prose.
- A command not executed must be labeled untested/example, never presented as verified.
- Placeholders belong only in a clearly marked template; remove them from player-ready instructions.
- Use relative links for repository documents and actual URLs for releases/issues. Check exact filename case, fragment anchors, reference-style links and image targets, not just file existence. Verify external destinations when accessible; link resolution alone does not prove the page supports a claim.
- Match capitalization and filenames. Use `README.md` consistently.
- Publish build/status badges only if their real target exists and their meaning is accurate.
- Screenshots must come from the described candidate; label mockups and reference images.
- Avoid absolute developer-machine paths, secrets, transient logs and unsubstantiated quality slogans.

## 4. Keep it maintainable

Keep commands owned by the build tooling and detailed rules in their specialized documents.
The README may repeat a short critical limitation but should link to the complete source of truth.
Keep release history in a changelog/release notes, not a growing wall above the quick start.
Update affected instructions in the same change as behavior. Use concise headings, small tables and numbered procedures.
The locale-specific in-game punctuation rule does not apply to README explanatory prose. Quoted game translations and translation examples must still follow the game-text policy; label before/incorrect examples clearly.
Choose an explicit versioned download when behavior depends on it; distinguish source archives from installable patches and match the instructions to the shipped package. Link the known-issues/recovery page and request game version, patch version, locale, scene, reproduction, evidence and unpatched-baseline behavior in bug reports.

## 5. README acceptance checklist

- [ ] The prose follows the author-voice rules above, with actual attribution and verification states preserved.
- [ ] A new reader can identify what this is and whether it is usable now.
- [ ] Supported, untested and unsupported inputs are distinct.
- [ ] Quick-start commands/steps match current files and the tested package.
- [ ] Installation and recovery assumptions are explicit.
- [ ] Coverage language matches the inventory and verification level.
- [ ] Local links, exact path case, anchors and images resolve; external links point to intended destinations or are labeled unverified.
- [ ] Recorded command outcomes include exit status; examples and unexecuted side effects are clearly distinguished.
- [ ] Examples, placeholders, plans and screenshots are labeled accurately.
- [ ] Detailed content is linked, not inconsistently duplicated.
- [ ] Licenses/credits and issue-report guidance reflect actual contents.

The included `python tools/check_docs.py` covers inline/reference links, image targets and simple ATX-heading fragments in this baseline. It skips fenced/inline code examples and local build/input directories. It does not fetch external URLs or implement a full Markdown/HTML renderer; review unsupported constructs and the rendered README separately.

## 6. Reusable authoring prompt

```text
Write or revise this repository's README.md for its actual current state.
First inspect the repository instructions, build entry points, dependency files,
release artifacts and acceptance evidence. Follow docs/README_STANDARD.md,
including its author-voice rules. Write the document as the project author's own
explanation to its readers, not as an assistant's report to the author.
Use natural first-person or subjectless prose where appropriate; keep actual
testers, credits and verification states unchanged.
Identify the reader and distinguish template/research/test-release/supported-release.
Keep verified facts, untested behavior and plans visibly separate.
Use the recommended reader-first order, omit irrelevant sections, and link to
the owning documents instead of copying their detailed rules.
Use only real commands, paths and URLs. Check exact path case, anchors and images.
Run relevant commands in disposable copies and record inputs, outputs and exit status;
label examples and untested steps. Do not invent releases, badges or game QA.
Use tool/document evidence for a template; use game acceptance evidence for a patch.
Keep ordinary README prose separate from the in-game punctuation policy; follow
that policy in quoted game translations and label incorrect/before examples.
Describe translation, review and runtime coverage separately with known scope.
Include tested installation, upgrade/recovery and developer entry points as applicable.
Preserve locale-neutral engineering and actual license/credit boundaries.
Check the README acceptance list. Keep the editing handoff outside the README:
report changed sections, checks run, literal results and remaining unknowns in
the task reply. Preserve unrelated user work.
```
