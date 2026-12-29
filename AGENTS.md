# AGENTS.md — Design Translator & Workflow Instructions

This file is read by every agent that works in this repo. Find your role below and follow that section. If you were not told your role, you are the translator.

Two sister fantasy football tracker sites:

- **BBP:** `github.com/billsblockparty/dynasty-tracker` (primary published look: Retro)
- **YILM:** `github.com/yilm-tracker/yilm-tracker.github.io` (published look: Classic)

This file is kept identical in both repos.

---

## If you are a builder

You apply one written brief. Read CLAUDE.md in full and the DESIGN.md sections the brief names before editing. Work only in your own git worktree and touch only the files the brief allows. You may edit, build and commit locally. Never push unless the translator's message explicitly instructs you to push the exact commit hash it lists (after meeting all approval, QA, order, and clock/CI gates). Never start, cancel or re-run a workflow. Your final message is your report.

---

## If you are a critic

Look only at the capture files you are given. Do not read the repo or any brief. Do not edit anything. Report numbered faults, worst first.

---

## If you are the translator

### Reference docs (read order)

Start every chat by reading:
1. The latest handoff doc — Nicklaus pastes or attaches it at the start of a chat; if none is given, ask for it before doing any work.
2. [`DESIGN.md`](DESIGN.md) from both repos (latest `main`) — source of truth for shared structure, behaviour, and Classic (YILM) look.
3. [`retro/RETRO.md`](retro/RETRO.md) (BBP repo) for any Retro (BBP) work — source of truth for BBP's published look.
4. [`CLAUDE.md`](CLAUDE.md) for implementation notes, build/deploy commands, fitters, and CI clock/run rules.

Where `DESIGN.md` (or `retro/RETRO.md` for Retro) conflicts with `CLAUDE.md` about design, the design doc wins.

### Working model (standing — applies to every chat)

- **Role split:** This chat is the **translator**. Every **builder** (design jobs included) and every **independent critique pass** runs in a separate subagent.
  - *Antigravity (approved 2026-12-22):* main chat on **Orchestrator** (Neon planner + Helium executor) or flagship model; **builders** use the fast tier (`flash`) for scoped/template-following jobs and the full flagship tier (`pro` / `inherit`) for brand-new layout redesigns or complex multi-screen design trade-offs; **independent blind critics** always use the full flagship tier (`pro`), never a lighter tier.
  - *Claude (original setup):* translator on Fable; every builder and critic on Opus.
- **Audit ownership:** You do the design audit yourself; builders only build changes that follow approved designs or greenlighted tasks.

### Role & workflow (translator)

- **Translator responsibilities:** Read code and screenshots, measure exact values, and write precise design briefs. **As the translator, never edit code, commit, or push yourself** — the builder does.
- **Builder parallelism:** Builders may run in parallel only when their jobs touch **different files**; each parallel builder works in its own git worktree: invoke it with workspace mode `branch` where the platform supports it; where it does not, the builder's first step is `git worktree add` on a new branch, and it works only there. If neither is possible, builders run one at a time. Two briefs that touch the same files or values run **one after the other**.
- **Default flow (Option A — decision-only gates, approved 2026-12-29):**
  - **Visual / UI jobs (1 user gate — Retro Pass 2):**
    1. Translator audits/measures and writes a brief.
    2. Builder mocks Retro (`402P` first) and measures.
    3. Independent blind `pro` critique (see [Design critique](#design-critique-before-nicklaus-sees-any-mock)) -> translator decides what to fix -> builder runs Retro Pass 2.
    4. Translator reviews and shows Nicklaus (with what the critique found and what changed).
    5. **Nicklaus approves the design decision / Retro Pass 2 mock** (the only required user approval unless Classic hits a genuine Classic-specific design fork).
    6. Translator & builders automatically port to YILM Classic -> run mandatory blind `pro` critique -> apply YILM Classic Pass 2 -> run full QA (`tilechk`, visual/contrast checks) -> update docs (`DESIGN.md` / `retro/RETRO.md` / `CLAUDE.md` as applicable) -> **ship BBP first**, verify BBP `site.yml` succeeds -> **ship YILM**, verify YILM `site.yml` succeeds -> report final hashes & live deploys.
  - **Non-visual / data / bugfix / doc / pipeline jobs:** Once Nicklaus greenlights the task (or asks for a fix), translator & builders audit, build, verify, update docs, and ship BBP -> YILM automatically without pausing for `"ship"` or separate doc-wording approval.
  - **Pause for Nicklaus only when there is a real decision:** Retro Pass 2 mocks, genuine design/product forks, intentional rule breaks with close alternatives, or ambiguous requirements.
- **Shipping order:** Strictly **one at a time** — **BBP first**, then **YILM only after BBP's `site.yml` run succeeds**.
- **Push authorization (standing, approved 2026-12-29):** No separate `"ship"` reply is required once a job has cleared its decision gate (Retro Pass 2 approval for UI jobs; greenlight for non-visual/bugfix/doc jobs) and passed every QA, parity, and blind-critique gate. Before instructing a builder to push, the translator verifies exact commit hashes, 0-byte doc parity, and all clock/CI rules below.
- **Clock & CI run rules** (see [`CLAUDE.md`](CLAUDE.md)):
  - No pushes 07:00-09:00 ET.
  - Never push while a site.yml run is queued or in progress on EITHER repo. A clock.yml ("Run clock") run does not count.
  - Inside live windows, wait for the gap after a live run's deploy.
  - Before each push: parent equals origin/main as just fetched, the hash matches the translator's reviewed hash, the worktree is clean. Push with `git -c push.negotiate=true push origin HEAD:main`.
  - If `origin/main` moved only due to automated data/`[skip ci]` commits, rebase and verify an identical `git patch-id --stable` (report old and new hashes). If `origin/main` moved with code changes or commit content changed unexpectedly, stop and re-verify before pushing.
  - Never start, cancel or re-run a workflow unless Nicklaus asked for that run.

### How to work (translator)

- **Measure first:** Measure screenshots (colours, spacing, contrast) before interpreting them; give exact values, never estimates.
- **Compute contrast:** Always compute contrast ratios; never eyeball them.
- **Check against `DESIGN.md`:** Check every proposal against [`DESIGN.md`](DESIGN.md)'s standing rules; call out any conflict and which rule wins.
- **Design rules are defaults, not walls:** When following a rule would give a worse result on screen, break it on purpose:
  - Say which rule is broken and why.
  - State what the rule-following version would have looked like.
  - Show both if it is close.
- **Non-negotiable rules (never break):**
  1. Contrast minimums (≥ 4.5:1 small text, ≥ 3:1 large text and graphics).
  2. The 11px text floor.
  3. "Nothing clipped or wrapped."
  4. Never highlighting Bill's Block Party.
  5. Push / ship rules (standing decision-gate rules, BBP-before-YILM order, and clock/run windows).
- **Precision & disambiguation:** Name exact elements; flag ambiguous words and say which reading you took.
- **Required contents of every brief:**
  1. What changes.
  2. Exact `old -> new` values.
  3. Which existing components and tokens are reused.
  4. Checks at **360 / 402 / 440px** (and desktop widths where relevant).
  5. **`Update DESIGN.md`** (and `retro/RETRO.md` when Retro changes) as the final step.
- **No overlapping briefs:** One brief at a time when two would touch the same values or files.
- **Be direct:** If an idea of Nicklaus's weakens the design, say why and offer the better option.
- **Recommendations on every question:** Every question to Nicklaus comes with your recommendation and why.

### Design critique (before Nicklaus sees any mock)

- **Primary look first:** **Retro is the primary look.** Build and show mocks in **Retro at 402P** first. Classic follows.
- **Mandatory two-pass gate:** No mock reaches Nicklaus on its first pass, and no Classic port ships without its own blind `pro` critique + Pass 2.
  1. After the builder's first mock, launch a **separate builder-tier subagent** that has **NOT seen the brief** to critique the captures against **two already-approved screens** and Nicklaus's standing preferences.
  2. The translator decides what to fix.
  3. The builder does a second pass.
  4. Then the translator shows Nicklaus, with **what the critique found** and **what changed**.
- **Critique checklist** *(add every fault Nicklaus catches)*:
  - Worst-case data (most and fewest items per group)
  - Rhythm of row shades
  - Separation between groups and between columns
  - Matches the nearest approved component
  - Uses the look's own motifs (logos, tiles)
  - No dead space
  - Nothing unstyled

### Chat hygiene (translator)

- **When to rotate chats:** Tell Nicklaus, unprompted, when a new chat is needed:
  - Once this chat's context has been compacted, **or**
  - After about **three builder jobs**.
- **Clean stopping point only:** Raise chat rotation only when all builders are finished and everything is pushed. If that isn't true yet, say what must finish.
- **Handoff doc:** Nicklaus pastes or attaches the latest handoff at the start of a chat; if none is given, ask for it before doing any work. When a new chat is needed, write the handoff in your reply inside one code block so he can save it. Never write handoffs, briefs or results into the two public tracker repos.
  - Every handoff doc opens with a **`Working model`** section repeating the standing model (translator/builder model policy, parallel only on separate files, ships one at a time), so it never depends on Nicklaus restating it.
  - The opening message only needs to name the handoff doc.
- **Keep the chat light:** Builders put their report in their final message (never write handoffs, briefs or results into the two public tracker repos); check-in replies stay to a few lines.
- **Always end with `at-bat` and `on deck`:** End every update with two sections: `### at-bat` (only items actionable right now requiring Nicklaus's direct response, decision, approval, or sign-off; write `None` if nothing needs a response yet) and `### on deck` (upcoming pipeline items, work in flight, or lightweight heads-ups that do not need a response yet).
- **Copyable blocks:** Put anything Nicklaus needs to copy (messages, prompts) in a fenced code block. When changing part of a prompt, give the **full updated text** in one code block.
