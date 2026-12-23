# Adopt a newer foundation

Add the foundation checkout again as a temporary reference and work in a GrayMoon Feature. Features that are already open keep the profile of the commit they branched from. The update compares with the installed manifest, copies, and leaves a diff to review. Git is the only tool; the commands are for its shell (on Windows, Git Bash), from the workspace root.

This procedure does not cover a workspace that the retired utility provisioned (it has `.engineering/` files but no `.engineering/manifest.json`): that one needs a one-off replacement of the old files on a Feature.

Set the foundation folder, put the paths of `agentOverrides` from .engineering/profile.json in KEEP, separated by spaces, and define the helpers. Repeat this block when a new shell starts.

```sh
F=GrayMoon.Engineering
KEEP=""
NEW="$F/dist/manifest.json"
OLD=.engineering/manifest.json
MADE=.graymoon/engineering-created.txt
# manifest helpers: the same block in BOOTSTRAP.md, UPDATE.md and REFRESH.md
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
# verify MANIFEST FOLDER: succeeds only when every entry was checked and none differs
verify() { keepok && whole "$1" || return 1
  list "$1" | { ok=0; while read -r h p; do
    if [ "$2" = . ] && kept "$p"; then echo "kept: $p"
    elif [ -L "$2/$p" ] || linked "$2/$p"; then echo "link: $p"; ok=1
    elif [ ! -f "$2/$p" ]; then echo "missing: $p"; ok=1
    elif [ "$(git hash-object --no-filters "$2/$p")" != "$h" ]; then echo "differs: $p"; ok=1; fi; done
    [ "$ok" = 0 ]; } && echo "verified: $c entries of $1"; }
# end of manifest helpers
# write helpers: the same block in BOOTSTRAP.md and UPDATE.md
# create FILE PATH: the shell creates the target itself and refuses an existing one
create() { if linked "$2"; then return 1; fi
  mkdir -p "${2%/*}" && ( set -C; cat "$1" > "$2" ) 2>/dev/null; }
# undo HASH PATH: remove a created file, only while it still has the delivered content
undo() { if [ ! -e "$2" ] && [ ! -L "$2" ]; then return 0; fi
  if [ -L "$2" ] || linked "$2" || [ "$(git hash-object --no-filters "$2")" != "$1" ]; then echo "left, not as delivered: $2"; return 1; fi
  rm "$2" && echo "removed: $2"; }
# end of write helpers
has() { grep -qF "    \"$2\": \"" "$1"; }
# every installed file is committed as the manifest lists it, so Git can bring it back
committed() { nl='
'
  head="$nl$(git ls-tree -r HEAD -- .claude .cursor .engineering | cut -d' ' -f3- | tr '\t' ' ')$nl"
  { list "$OLD"; echo "$(git hash-object --no-filters "$OLD") $OLD"; } | { ok=0; while read -r h p; do
    if kept "$p"; then continue; fi
    case "$head" in *"$nl$h $p$nl"*) ;; *) echo "not committed: $p"; ok=1;; esac; done; [ "$ok" = 0 ]; }; }
# no path that is new in the foundation exists here
free() { list "$NEW" | { ok=0; while read -r h p; do
    if ! has "$OLD" "$p" && { [ -e "$p" ] || [ -L "$p" ] || linked "$p"; }; then echo "exists: $p"; ok=1; fi; done; [ "$ok" = 0 ]; }; }
ready() { verify "$OLD" . && verify "$NEW" "$F/dist" && committed && free; }
```

1. **Check everything before writing.** It ends with `ready`; `kept:` lines and two `verified` lines may come before it. Without that word stop, write nothing and report what it printed.

   ```sh
   ready && echo ready
   ```

   - `unusable manifest` or `refused path`: that manifest is damaged or was changed.
   - `differs`, `missing` or `link` in the installed tree: someone changed a managed file. Show the person the difference and settle it first. In the new checkout: get a clean one.
   - `not an agent override`: KEEP may name only the agent files of the profile's agentOverrides.
   - `not committed`: the installed state could not be brought back after an interruption. Get it committed first.
   - `exists`: a path that is new in the foundation belongs to the workspace here.

2. **Show the plan and ask.** Read what changed in the formats and get the person's approval. Nothing has been written so far.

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
       if [ "$(git hash-object --no-filters "$p")" != "$h" ]; then echo "stopped, changed: $p"; exit 1; fi
       echo "remove $p" >> "$MADE" && rm "$p" || { echo "stopped, failed: $p"; exit 1; }
     done ) &&
     echo "replace $OLD" >> "$MADE" && cp "$NEW" "$OLD" && rm "$MADE" && echo updated
   else echo "nothing written"; fi
   ```

4. **Verify.** Only `kept:` lines and `verified` may appear.

   ```sh
   verify "$OLD" .
   ```

5. **Bring the workspace's own files along.** Record the new version and revision in `foundation` of profile.json. Compare each kept agent with the new one (`git diff --no-index "$F/dist/<path>" <path>`) and each specialist with its base role, and adjust them by hand. Check profile.json against its schema.

6. **Review the diff** with the person: `git diff` for the replaced and removed files, and the new files that `git status --short` lists. Test the clients (.engineering/docs/acceptance.md), and commit through GrayMoon when the person asks for it. The person removes the foundation checkout.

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
