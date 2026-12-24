# Bootstrap a workspace

Work from the root of the target GrayMoon workspace: the folder with graymoon.json, an independent Git repository. Do it in a GrayMoon Feature, so that the result is one reviewable change. This checkout is a temporary reference; when its folder has another name, find it by repository identity in graymoon.json or through GrayMoon MCP and use that name below.

Nothing from the foundation runs in the workspace. Provisioning copies the tree in `dist/` and checks it with Git. Git is the only tool the commands below need; they are for its shell (on Windows, Git Bash). Choosing the models also asks each client which models it offers.

Paths in this document that start with `base/`, `bootstrap/`, `docs/`, `templates/` or `dist/` are in the foundation folder. Paths that start with `.engineering/`, `.claude/`, `.cursor/` or `.graymoon/` are in the workspace.

This procedure is for a workspace without an installation. With `.engineering/manifest.json` use UPDATE.md. With `.engineering/` files but no manifest, from an earlier foundation, use REPLACE.md.

Never create .gitmodules or gitlinks, and never turn repositories into submodules. During discovery change nothing: no product source, no commit, no permission change, no document removed.

## 1. Discover

1. Resolve the workspace, the context, the repositories, their revisions, reference flags and uncommitted changes with gm_workspace_status. Leave the foundation out of the product analysis. Without GrayMoon MCP, read the files and Git only, and record mutation as blocked.
2. Read base/constitution.md, base/skill-ownership.json, base/policies/policies.json and bootstrap/SKILL.md.
3. Use CodeGraph for discovery when the workspace has an index: check its root, freshness and coverage, and verify findings in source. Without it, search the source and record the gap. Inspect the effective build configuration, frameworks, Native AOT targets and CI.
4. Audit documents with bootstrap/documentation-audit.md, and every client instruction file with docs/instruction-ownership.md. Consolidate nothing yet.
5. Complete the assessment: bootstrap/workspace-assessment.md and bootstrap/git-policy-assessment.md.

## 2. Propose

Copy templates/profile.json and templates/workspace-assessment.json to the ignored `.graymoon/` folder of the workspace and fill them in there, as docs/profile.md describes. Record the version and the Git revision of this foundation checkout in `foundation`.

Choose the models with base/skills/gm-model-selection/SKILL.md, up to its proposal: find out which models each client offers, and fill in `models` and `modelExclusions`. Its `.engineering/models.json` and `.engineering/agents/` are base/models.json and base/agents/ here.

Show the person: the profile and the assessment with their `git hash-object` hashes, the paths that will be created (section 3, step 1), the proposed model of each agent and specialist with the reason where it is not the first choice, the specialist agents and agent overrides you intend to write, coverage gaps, the proposed disposition of documents and instruction files, open decisions, and the Git policy recommendation.

Stop until the person approves. The approval covers the files in sections 3 and 4 and nothing else: no commit, no change to existing files.

## 3. Copy and verify

Define this in the shell, with the name of the foundation folder. Repeat it when a new shell starts.

```sh
F=GrayMoon.Engineering
KEEP=""
NEW="$F/dist/manifest.json"
MADE=.graymoon/engineering-created.txt
# manifest helpers: the same block in BOOTSTRAP.md, UPDATE.md, REFRESH.md and REPLACE.md
# usable entries as "hash path"; anything outside the three folders is refused
list() { sed -n 's/^    "\([^"]*\)": "\([0-9a-f]\{40\}\)",\{0,1\}$/\2 \1/p' "$1" | while read -r h p; do
  case "$p" in
    *..*|*//*|*/./*|*/) echo "refused path in $1: $p" >&2;;
    .claude/*|.cursor/*|.engineering/*) echo "$h $p";;
    *) echo "refused path in $1: $p" >&2;;
  esac; done; }
# the manifest is as delivered (no carriage returns, which some tools hide) and has as many usable entries as it says
whole() { if [ "$(($(tr -cd '\r' < "$1" | wc -c)))" -ne 0 ]; then echo "unusable manifest $1: its line endings were converted"; return 1; fi
  n=$(($(list "$1" | wc -l))); c=$(sed -n 's/^  "count": \([0-9]\{1,\}\),$/\1/p' "$1")
  if [ "$n" -eq 0 ] || [ "$n" != "$c" ]; then echo "unusable manifest $1: $n usable entries, count is '$c'"; return 1; fi; }
keepok() { bad=$(printf '%s\n' "$KEEP" | tr ' ' '\n' | grep -v '^$' | grep -vE '^\.(claude|cursor)/agents/gm-[a-z0-9-]+\.md$')
  if [ -n "$bad" ]; then echo "not an agent override: $bad"; return 1; fi; }
kept() { case " $KEEP " in *" $1 "*) return 0;; *) return 1;; esac; }
# a folder on the way to $1 is a link
linked() { d=$1; while [ "$d" != "${d%/*}" ]; do d=${d%/*}; if [ -L "$d" ]; then return 0; fi; done; return 1; }
# hashes FOLDER OPTION: for each "x path" read, print "x hash path" with the hash of FOLDER/path; one Git process for all of them
hashes() { in=$(cat); if [ -z "$in" ]; then return 0; fi
  { printf '%s\n' "$in" | while read -r h p; do case "$1" in .) echo "$p";; *) echo "$1/$p";; esac; done | git hash-object $2 --stdin-paths; echo; printf '%s\n' "$in"; } |
    awk '!b && $0 == "" { b = 1; next } !b { a[++n] = $0; next } { i++; print $1, (i in a ? a[i] : "-"), substr($0, length($1) + 2) }'; }
# neutral PATH: an agent file on standard input as it was delivered, without the model the workspace chose: line 4 only, and only a plain id
neutral() { case "$1" in
  .claude/agents/gm-*.md) sed '4s/^model: [a-z0-9][a-z0-9.-]*$/model: inherit/';;
  .cursor/agents/gm-*.md) sed '4{/^model: [a-z0-9][a-z0-9.-]*$/d;}';;
  *) return 1;; esac; }
# pinned HASH PATH: the file is the delivered agent apart from its model; carriage returns and the last newline are looked at first, because some sed drop the one and add the other
pinned() { case "$2" in .claude/agents/gm-*.md|.cursor/agents/gm-*.md) ;; *) return 1;; esac
  [ "$(($(tr -cd '\r' < "$2" | wc -c)))" -eq 0 ] && [ -z "$(tail -c 1 "$2")" ] && [ "$(neutral "$2" < "$2" | git hash-object --stdin)" = "$1" ]; }
# owned MANIFEST: the model of the agent files that are the workspace's own, the overrides in KEEP and the specialists
owned() { for p in .claude/agents/gm-*.md .cursor/agents/gm-*.md; do
  if [ -f "$p" ] && { kept "$p" || ! grep -qF "    \"$p\": \"" "$1"; }; then m=$(sed -n '4s/^model: *//p' "$p"); echo "model: $p ${m:-none in line 4}"; fi; done; }
# verify MANIFEST FOLDER: succeeds only when every entry was checked and none differs; in the workspace it prints the model an agent was given
verify() { keepok && whole "$1" || return 1
  todo=$(list "$1" | while read -r h p; do
    if [ "$2" = . ] && kept "$p"; then echo "kept: $p"
    elif [ -L "$2/$p" ] || linked "$2/$p"; then echo "link: $p"
    elif [ ! -f "$2/$p" ]; then echo "missing: $p"
    else echo "$h $p"; fi; done)
  said=$(printf '%s\n' "$todo" | grep -E '^(kept|link|missing): '; printf '%s\n' "$todo" | grep -vE '^((kept|link|missing): |$)' | hashes "$2" --no-filters | while read -r h a p; do
    if [ "$a" = "$h" ]; then echo same
    elif [ "$2" = . ] && pinned "$h" "$p"; then echo "model: $p $(sed -n '4s/^model: //p' "$p")"
    else echo "differs: $p"; fi; done)
  printf '%s\n' "$said" | grep -vE '^(same)?$'
  if [ "$2" = . ]; then owned "$1"; fi
  if printf '%s\n' "$said" | grep -qE '^(link|missing|differs): '; then return 1; fi
  if [ "$(($(printf '%s\n' "$said" | wc -l)))" -ne "$c" ]; then echo "not every entry of $1 was checked"; return 1; fi
  echo "verified: $c entries of $1"; }
# end of manifest helpers
# write helpers: the same block in BOOTSTRAP.md, UPDATE.md and REPLACE.md
# create FILE PATH: the shell creates the target itself and refuses an existing one
create() { if linked "$2"; then return 1; fi
  mkdir -p "${2%/*}" && ( set -C; cat "$1" > "$2" ) 2>/dev/null; }
# undo HASH PATH: remove a created file, only while it still has the delivered content
undo() { if [ ! -e "$2" ] && [ ! -L "$2" ]; then return 0; fi
  if [ -L "$2" ] || linked "$2" || [ "$(git hash-object --no-filters "$2")" != "$1" ]; then echo "left, not as delivered: $2"; return 1; fi
  rm "$2" && echo "removed: $2"; }
# end of write helpers
# no target exists, also not as a link, and no folder on the way is a link
absent() { whole "$NEW" || return 1
  { list "$NEW"; echo "- .engineering/manifest.json"; } | { ok=0; while read -r h p; do
    if [ -e "$p" ] || [ -L "$p" ] || linked "$p"; then echo "exists: $p"; ok=1; fi; done; [ "$ok" = 0 ]; }; }
# Git ignores no target
tracked() { whole "$NEW" || return 1
  { list "$NEW" | cut -d' ' -f2-; echo .engineering/manifest.json; } | git check-ignore --stdin --no-index
  if [ $? != 1 ]; then echo "ignored by Git, or Git could not tell"; return 1; fi; }
```

1. **Show the paths that will be created**, for the proposal in section 2.

   ```sh
   list "$NEW" | cut -d' ' -f2-; echo .engineering/manifest.json
   ```

2. **Check everything before writing.** It ends with `ready`. Without that word stop, write nothing and report what it printed.

   ```sh
   verify "$NEW" "$F/dist" && absent && tracked && echo ready
   ```

   - `unusable manifest`, `refused path`, `differs`, `missing` or `link`: the foundation checkout is damaged or was changed. Get a clean one.
   - `exists`: the workspace already has that path. Existing files are never overwritten, also not when they look the same. The person decides what happens to them.
   - `ignored by Git`, after the paths: an ignore rule would keep these files out of other checkouts and Features. The person decides about the rule; then run the check again. Do not force the files into Git.

3. **Copy.** The block runs the checks again and writes nothing unless they pass. The shell creates each file itself and refuses a path that appeared in the meantime; the block stops there. While it runs it notes each file in `.graymoon/engineering-created.txt`; it removes that log when it ends with `copied`.

   ```sh
   if verify "$NEW" "$F/dist" && absent && tracked; then
     mkdir -p .graymoon && : > "$MADE" &&
     { list "$NEW"; echo "- .engineering/manifest.json"; } | ( while read -r h p; do
       from="$F/dist/$p"; if [ "$h" = - ]; then from=$NEW; fi
       echo "$p" >> "$MADE" && create "$from" "$p" || { echo "stopped, exists or failed: $p"; exit 1; }
     done ) && rm "$MADE" && echo copied
   else echo "nothing written"; fi
   ```

4. **Verify the copy.** It prints only `verified` with the number of entries.

   ```sh
   verify .engineering/manifest.json .
   ```

5. **Look at the effect on files that were already there.** The delivered `.gitattributes` files turn off line-ending conversion. In `.claude/` and `.cursor/` they name each managed file, so the workspace's own files there keep their rules. In `.engineering/` the rule is `* -text` and applies to every file, also to one the workspace already had there. When a file is shown as modified, show it to the person before going on.

   ```sh
   git status --short -- .claude .cursor .engineering
   ```

**After an interruption** the log is still there and nothing is committed. When the person agrees, this removes the files step 3 created, and only while they still have the delivered content. Everything else stays and is reported as `left`: look at it with the person, because it is either the workspace's own file or a half-written copy. The log is kept until nothing is left. Then start again at step 2.

```sh
if whole "$NEW" && [ -f "$MADE" ]; then
  { list "$NEW"; echo "$(git hash-object --no-filters "$NEW") .engineering/manifest.json"; } | ( ok=0; while read -r h p; do
    if grep -qxF -e "$p" "$MADE"; then undo "$h" "$p" || ok=1; fi; done; [ "$ok" = 0 ] ) &&
  rm "$MADE" && echo "undone" || echo "log kept: $MADE"
else echo "nothing removed"; fi
```

## 4. Write the workspace's own files

These are not in the manifest, and the workspace owns them:

- `.engineering/profile.json` and `.engineering/workspace-assessment.json`, the approved files from `.graymoon/`. Hash both again with `git hash-object` and compare with the hashes the person approved; when one differs, stop and get the new content approved. Copy only when the target does not exist;
- one file per provider for each specialist, from `.engineering/templates/agents/`;
- a workspace skill where the profile lists one (docs/profile.md);
- the model line of each agent, from `models` in the approved profile, as gm-model-selection describes under Apply. It is line 4 of a delivered agent file and the only line a workspace may set there.

A managed file is never edited. Apart from the model line, the one exception is an agent file the profile names in `agentOverrides`, for a tool list or a skill: from then on the workspace owns it.

The reviewers are read-only and have no shell. They cannot compute hashes or diffs: the test engineer writes that evidence and must not be the implementer (docs/work-items.md). Ask the person, or read the client's MCP configuration, for two servers and their names:

- GrayMoon: gm_workspace_status and gm_ci, for the reviewers and the test engineer;
- CodeGraph: codegraph_explore, for the roles that discover code or judge impact. It is optional: without it those roles search the source.

What a delivered agent file carries differs per client:

- **Claude**: the `tools` line names these tools for servers registered as `graymoon` and `codegraph`. When the client uses other names, override the agent files with the right ones. A specialist reviewer needs the same tools as its base role.
- **Cursor**: the file carries the instructions and `readonly: true` for a read-only role. It names no tool, and it does not limit the test engineer. Which MCP tools an agent may call is set in Cursor: check there that the reviewers can call the two GrayMoon tools.

Then set KEEP to the paths in `agentOverrides`, separated by spaces, and run the verification of step 4 again. Besides `verified` it prints only `kept:` lines, for exactly those paths, and `model:` lines, which must agree with `models` in the profile.

Existing AGENTS.md, CLAUDE.md, rules and skills stay as they are. Propose a short reference to .engineering/INSTRUCTIONS.md; adding it, and every migration of instructions or documents, is separate approved work.

## 5. Check and hand over

Review the result with the person. Every file is new, so `git diff` shows nothing: `git status --short` lists them, step 1 lists those that come from the foundation, and the rest are the workspace's own files, which the person reads in full. Commit through GrayMoon only when the person asks for it (docs/git-autonomy.md). Start the client in the root of the Feature, where the new files are, and go through docs/acceptance.md. In the workspace's main checkout they work only after the merge. The person removes the foundation checkout when the workspace has been shown to work without it.

**Check the models** with the person, in every client of `providers`, as gm-model-selection describes under Check. Record one outcome for each agent in `modelCheck` and report all of them, agent by agent, at hand-over. An agent nobody checked is not checked; never count it as passed.

Keep unresolved decisions visible. A check in the foundation's own repository says nothing about this workspace.
