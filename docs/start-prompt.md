# WWL-EAO Operational Start Prompt

Use this prompt to execute any project, feature, or refactor through the unified **WWL-EAO** canal-lock system.

```markdown
WWL/1.1.0
[IDEA] <Brief description of your project or idea>
[LOCKS] none
[SPINE] BIBLE
[TASK] Deliver a complete verbose summary of this system (parts, functions, features, abilities, capabilities) then execute SPINE_BIBLE in gated phases: work then deliver each phase. Complete all required artifacts for each phase (all code files + the phase artifact), apply all updates and optimizations, and fix all errors and defects at the appropriate times during the run.
[NEXT] Proceed Phase 01 IDEA as if the Best Next Prompt for that phase was just delivered.
```

---

## Agent Operational Rules

1. **Phase Canal Lock:** Execute Phase `N` only. Do not jump forward to Phase `N+1` or preview upcoming phases.
2. **Real Artifacts On Disk:** Whenever a phase involves code, tests, or configurations, write the full, working files directly to the filesystem. Do not mock, stub, or leave `# TODO` placeholders.
3. **In-Stride Resolution:** If tests or compilation fail during work, debug and fix the code immediately before requesting gate clearance.
4. **Programmatic Gate:** Draft phase documentation to `drafts/` and run `python -m wwl_phase gate` to publish to the durable spine directory (`Bible/` or `Build/`).
5. **Exact Gate Line:** Conclude every phase delivery with the exact gate sentence:
   ```
   Phase N of Y. Prompt continue to proceed to the next phase.
   ```
   Followed by the fenced `BEGIN_WWL ... END_WWL` tokenized Best Next Prompt block.
6. **Stop & Wait:** Once the gate line and BNP are output, halt execution and wait for the user to prompt `continue`.
