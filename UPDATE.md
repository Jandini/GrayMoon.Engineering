# Adopt a newer foundation

Add the foundation checkout again as a temporary reference and work in a GrayMoon Feature. Features that are already open keep the profile of the commit they branched from. The update compares with the installed manifest, copies, and leaves a diff to review. Git is the only tool; the commands are for its shell (on Windows, Git Bash), from the workspace root.

A workspace that has `.engineering/` files but no `.engineering/manifest.json` has an earlier installation that this procedure cannot compare. Follow REPLACE.md of the foundation checkout first.

Set the foundation folder, put the paths of `agentOverrides` from .engineering/profile.json in KEEP, separated by spaces, and define the helpers. Repeat this block when a new shell starts.

```sh
F=GrayMoon.Engineering
KEEP=""
NEW="$F/dist/manifest.json"
OLD=.engineering/manifest.json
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
has() { grep -qF "    \"$2\": \"" "$1"; }
# every installed file is committed as it is now, with the model an agent was given, so Git can bring it back
committed() { nl=$(printf '\n.'); nl=${nl%.}
  head="$nl$(git ls-tree -r HEAD -- .claude .cursor .engineering | cut -d' ' -f3- | tr '\t' ' ')$nl"
  { list "$OLD"; echo "- $OLD"; } | while read -r h p; do if ! kept "$p"; then echo "$h $p"; fi; done | hashes . --no-filters | { ok=0; while read -r h a p; do
    case "$head" in *"$nl$a $p$nl"*) ;; *) echo "not committed: $p"; ok=1;; esac; done; [ "$ok" = 0 ]; }; }
# no path that is new in the foundation exists here
free() { list "$NEW" | { ok=0; while read -r h p; do
    if ! has "$OLD" "$p" && { [ -e "$p" ] || [ -L "$p" ] || linked "$p"; }; then echo "exists: $p"; ok=1; fi; done; [ "$ok" = 0 ]; }; }
ready() { verify "$OLD" . && verify "$NEW" "$F/dist" && committed && free; }
```

1. **Check everything before writing.** It ends with `ready`; `kept:` lines, `model:` lines (the model an agent was given, also an override or a specialist) and two `verified` lines may come before it. Without that word stop, write nothing and report what it printed.

   ```sh
   ready && echo ready
   ```

   - `unusable manifest` or `refused path`: that manifest is damaged or was changed.
   - `differs`, `missing` or `link` in the installed tree: someone changed a managed file. The one change a workspace may make is a plain model id in line 4 of an agent file. Show the person the difference and settle it first. In the new checkout: get a clean one.
   - `not an agent override`: KEEP may name only the agent files of the profile's agentOverrides.
   - `not committed`: the installed state could not be brought back after an interruption. Get it committed first.
   - `exists`: a path that is new in the foundation belongs to the workspace here.

2. **Show the plan and ask.** Get the person's approval. An agent file that is replaced loses its model line here and gets it back in step 6. Nothing has been written so far.

   ```sh
   if whole "$OLD" && whole "$NEW"; then
     list "$NEW" | while read -r h p; do if kept "$p"; then echo "kept: $p"
       elif ! has "$OLD" "$p"; then echo "add: $p"
       elif ! grep -qF "\"$p\": \"$h\"" "$OLD"; then echo "replace: $p"; fi; done
     list "$OLD" | while read -r h p; do if ! has "$NEW" "$p"; then if kept "$p"; then echo "kept: $p"; else echo "remove: $p"; fi; fi; done
   fi
   ```

3. **Write.** The block runs the checks again and writes nothing unless they pass. It copies the new tree, then deletes the paths the new manifest no longer lists, then installs the new manifest; a step runs only when the one before succeeded. An unchanged file is not touched, a kept one is skipped and reported, and a new path is refused when something is there. While it runs it notes each path before touching it in `.graymoon/engineering-created.txt`; it removes that log when it ends with `updated`.

   ```sh
   if ready; then
     mkdir -p .graymoon && : > "$MADE" &&
     list "$NEW" | ( while read -r h p; do
       if kept "$p"; then echo "kept: $p"
       elif ! has "$OLD" "$p"; then
         echo "add $p" >> "$MADE" && create "$F/dist/$p" "$p" || { echo "stopped, exists or failed: $p"; exit 1; }
       elif ! grep -qF "\"$p\": \"$h\"" "$OLD"; then
         echo "replace $p" >> "$MADE" && cp "$F/dist/$p" "$p" || { echo "stopped, failed: $p"; exit 1; }
       fi
     done ) &&
     list "$OLD" | ( while read -r h p; do
       if has "$NEW" "$p"; then continue; fi
       if kept "$p"; then echo "kept: $p"; continue; fi
       if [ "$(git hash-object --no-filters "$p")" != "$h" ] && ! pinned "$h" "$p"; then echo "stopped, changed: $p"; exit 1; fi
       echo "remove $p" >> "$MADE" && rm "$p" || { echo "stopped, failed: $p"; exit 1; }
     done ) &&
     echo "replace $OLD" >> "$MADE" && cp "$NEW" "$OLD" && rm "$MADE" && echo updated
   else echo "nothing written"; fi
   ```

4. **Verify.** Only `kept:` lines, `model:` lines and `verified` may appear.

   ```sh
   verify "$OLD" .
   ```

5. **Bring the workspace's own files along.** Record the new version and revision in `foundation` of profile.json. Compare each kept agent with the new one (`git diff --no-index "$F/dist/<path>" <path>`) and each specialist with its base role, and adjust instructions, tools and skills by hand. Check profile.json against its schema.

   From profile version 2 (foundation 0.2.0) to 3: set `profileVersion` to 3 and add `models`, `modelExclusions` and `modelCheck`; step 6 fills them. A model is no longer a reason for an override: when a kept agent differs from the new file only in its model line, take the new file, remove the entry from agentOverrides and KEEP, and give the agent its model in step 6.

   From foundation 0.3.0 to 0.3.1: `profileVersion` stays 3 and nothing has to change. `state` of an instructionMigration entry and the disposition `done` of a finding are new and optional; the next /gm-refresh sets them.

   From foundation 0.3.1 to 0.3.2: `profileVersion` stays 3 and nothing has to change. `state` of an instructionMigration entry is now defined for each action (.engineering/docs/profile.md); the next /gm-refresh checks the entries against it. Step 4 now also prints the model of overrides and specialists.

   From foundation 0.3.2 to 0.3.3: `profileVersion` stays 3 and nothing has to change. The next /gm-refresh checks the text and `dependsOn` of done findings (.engineering/docs/workspace-assessment.md), the agent files of the specialists and instruction files without an entry (.engineering/docs/profile.md).

   From foundation 0.3.3 to 0.3.4: `profileVersion` stays 3 and nothing has to change. A correction inside a /gm-refresh now keeps the work authorization (.engineering/docs/git-autonomy.md) and the records of the earlier round (.engineering/docs/work-items.md).

6. **Choose and check the models.** Follow the installed skill gm-model-selection (`.claude/skills/gm-model-selection/SKILL.md` or `.cursor/skills/gm-model-selection/SKILL.md`). It finds out which models each client in `providers` offers now, proposes the highest available one of each role's order, waits for the person's approval, and writes `models` in profile.json and the model line of every agent and specialist, also of those step 3 replaced. When the approved choice is still available, propose it unchanged. Then run step 4 again: each `model:` line it prints must be the one in profile.json. The skill ends with a check by the person of the model that really ran; report one outcome for each agent.

7. **Review the diff** with the person: `git diff` for the replaced and removed files, and the new files that `git status --short` lists. Test the clients (.engineering/docs/acceptance.md), and commit through GrayMoon when the person asks for it. The person removes the foundation checkout when it was added for the update; the foundation's source repository stays when it is a repository of the workspace.

**After an interruption** the log is still there and nothing is committed. When the person agrees, this restores from the last commit only the managed files the log names, and removes the files step 3 added, only while they still have the delivered content. Everything else stays; what could not be undone is reported and the log is kept. Then start again at step 1.

```sh
back() { git restore --source=HEAD --worktree -- "$1" && echo "restored: $1"; }
if keepok && [ -f "$MADE" ] && whole "$NEW" &&
  { ! grep -qxF -e "replace $OLD" "$MADE" || back "$OLD"; } && whole "$OLD"; then
  bad=0
  list "$OLD" | ( ok=0; while read -r h p; do
    if grep -qxF -e "replace $p" -e "remove $p" "$MADE" && ! kept "$p"; then
      if linked "$p" || ! back "$p"; then echo "not restored: $p"; ok=1; fi; fi; done; [ "$ok" = 0 ] ) || bad=1
  list "$NEW" | ( ok=0; while read -r h p; do
    if grep -qxF -e "add $p" "$MADE"; then undo "$h" "$p" || ok=1; fi; done; [ "$ok" = 0 ] ) || bad=1
  if [ "$bad" = 0 ]; then rm "$MADE" && verify "$OLD" . && echo "undone"; else echo "log kept: $MADE"; fi
else echo "nothing restored"; fi
```

An update never weakens a workspace policy and never touches instructions written by people.
