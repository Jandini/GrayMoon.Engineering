# Replace an installation that has no manifest

For a workspace that has files of an earlier foundation in `.engineering/`, `.claude/` or `.cursor/` but no `.engineering/manifest.json`: BOOTSTRAP.md refuses it because the files exist, and UPDATE.md because it cannot compare. This procedure replaces those files once. Afterwards UPDATE.md applies.

Work from the root of a GrayMoon Feature. Git is the only tool the commands need; they are for its shell (on Windows, Git Bash). Nothing is replaced or removed that is not committed, so Git can bring every file back.

Three kinds of files are told apart:

- **Files of the old installation.** Its record names them: `.engineering/foundation.lock.json`, or the list a person kept when it was installed by hand. RECORD is that file. It has to name each path in double quotes and to be committed together with the files it names. Without a record stop: nobody can tell then which files belong to the workspace.
- **Files the workspace owns.** profile.json, workspace-assessment.json, `workspace-*` skills and every agent the new foundation does not deliver are left alone, also when the record names them. Put further paths of this kind in OWN.
- **Everything else** in the three folders is not named by the record. It is left alone and listed as `left`, whether Git has it or not.

Set the values, with the paths separated by spaces, and define the helpers. Repeat this block when a new shell starts.

```sh
F=GrayMoon.Engineering
RECORD=.engineering/foundation.lock.json
OWN=""
ACCEPT=""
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
in_list() { case " $1 " in *" $2 "*) return 0;; *) return 1;; esac; }
owned() { case "$1" in
  .engineering/profile.json|.engineering/workspace-assessment.json|.claude/agents/*|.cursor/agents/*|.claude/skills/workspace-*|.cursor/skills/workspace-*) return 0;;
  *) in_list "$OWN" "$1";; esac; }
# the commit that added the record
base() { git log --diff-filter=A --format=%H -1 -- "$RECORD"; }
tool() { if command -v sha256sum > /dev/null; then echo sha256sum; elif command -v shasum > /dev/null; then echo "shasum -a 256"; fi; }
# the SHA-256 hashes the record has, as "hash path", for files that are here
recorded() { tr -d '\r' < "$RECORD" | tr ',{}' '\n\n\n' | sed -n 's/^[^"]*"\([^" ]*\)": *"\([0-9a-f]\{64\}\)"[^"]*$/\2 \1/p' | while read -r h p; do if [ -f "$p" ]; then echo "$h $p"; fi; done; }
# rehashed: the paths whose content is not the recorded one, also not with other line endings
rehashed() { t=$(tool); pairs=$(recorded); if [ -z "$t" ] || [ -z "$pairs" ]; then return 0; fi
  got="$nl$(printf '%s\n' "$pairs" | cut -d' ' -f2- | xargs $t | sed 's/^\([0-9a-f]*\) [ *]/\1 /')$nl"
  printf '%s\n' "$pairs" | while read -r h p; do case "$got" in *"$nl$h $p$nl"*) continue;; esac
    if [ "$(tr -d '\r' < "$p" | $t | cut -c1-64)" = "$h" ] || [ "$(tr -d '\r' < "$p" | awk '{ printf "%s\r\n", $0 }' | $t | cut -c1-64)" = "$h" ]; then continue; fi
    echo "$p"; done; }
# doubt PATH: say why a file of the old installation may have been edited; nothing when it was not, or when the person accepted it
# different content is the strongest sign, so it is reported before what the history says
doubt() { if in_list "$ACCEPT" "$1"; then return 1; fi
  case "$names" in *"\"$1\""*) ;; *) if [ "$1" != "$RECORD" ]; then echo "stop, not in the record: $1"; return 0; fi;; esac
  case "$other" in *"$nl$1$nl"*) echo "stop, differs from the record: $1"; return 0;; esac
  case "$since" in *"$nl$1$nl"*) echo "stop, changed after the installation: $1"; return 0;; esac
  case "$added" in *"$nl$1$nl"*) ;; *) echo "stop, committed before the record: $1"; return 0;; esac
  return 1; }
# plan: one line per path, from the new manifest, the record, Git and the files; it writes nothing
plan() { nl=$(printf '\n.'); nl=${nl%.}
  new="$nl$(list "$NEW")$nl"; names=$(cat "$RECORD"); trees=".claude .cursor .engineering"
  head=$(git ls-tree -r HEAD -- $trees | cut -d' ' -f3- | tr '\t' ' ')
  since="$nl$(git diff --name-only "$(base)" HEAD -- $trees)$nl"
  added="$nl$(git diff-tree -r --root --no-commit-id --name-only --diff-filter=A "$(base)" -- $trees)$nl"
  other="$nl$(rehashed)$nl"
  list "$NEW" | while read -r h p; do
    if in_list "$OWN" "$p"; then echo "stop, the foundation delivers it: $p"
    elif linked "$p" || [ -L "$p" ]; then echo "stop, a link: $p"
    elif [ ! -e "$p" ]; then echo "add: $p"
    else case "$nl$head$nl" in
      *"$nl$h $p$nl"*) echo "same: $p";;
      *) doubt "$p" || echo "replace: $p";; esac; fi; done
  printf '%s\n' "$head" | while read -r h p; do
    case "$new" in *" $p$nl"*) continue;; esac
    if owned "$p"; then echo "own: $p"; continue; fi
    case "$names" in *"\"$p\""*) ;; *) if [ "$p" != "$RECORD" ]; then echo "left: $p"; continue; fi;; esac
    if linked "$p" || [ -L "$p" ]; then echo "stop, a link: $p"
    else doubt "$p" || echo "remove: $p"; fi; done
  # what Git does not have; a folder with only ignored files is one line
  { git ls-files --others --exclude-standard -- $trees; git ls-files --others --ignored --exclude-standard --directory -- $trees; } | while read -r p; do
    case "$new" in *" $p$nl"*) continue;; esac
    if owned "$p"; then echo "own: $p"; continue; fi
    case "$names" in *"\"$p\""*) echo "stop, in the record but not committed: $p";; *) echo "left: $p";; esac; done; }
# every file the plan replaces or removes is in the last commit with this content, so Git can bring it back; line endings may be converted
committed() { nl=$(printf '\n.'); nl=${nl%.}
  head="$nl$(git ls-tree -r HEAD -- .claude .cursor .engineering | cut -d' ' -f3- | tr '\t' ' ')$nl"
  touched=$(printf '%s\n' "$1" | sed -n -e 's/^same: /- /p' -e 's/^replace: /- /p' -e 's/^remove: /- /p')
  { printf '%s\n' "$touched" | hashes . ""; printf '%s\n' "$touched" | hashes . --no-filters; } | {
    good=$nl; all=
    while read -r x a p; do all="$all$p$nl"; case "$head" in *"$nl$a $p$nl"*) good="$good$p$nl";; esac; done
    printf '%s' "$all" | sort -u | { ok=0; while read -r p; do case "$good" in *"$nl$p$nl"*) ;; *) echo "not committed: $p"; ok=1;; esac; done; [ "$ok" = 0 ]; }; }; }
# Git ignores nothing the plan writes
tracked() { { printf '%s\n' "$1" | sed -n -e 's/^add: //p' -e 's/^same: //p' -e 's/^replace: //p'; echo .engineering/manifest.json; } | git check-ignore --stdin --no-index
  if [ $? != 1 ]; then echo "ignored by Git, or Git could not tell"; return 1; fi; }
ready() { if [ -e .engineering/manifest.json ]; then echo "there is a manifest: use UPDATE.md"; return 1; fi
  if [ ! -f "$RECORD" ] || [ -z "$(base)" ]; then echo "no committed record: $RECORD"; return 1; fi
  if [ "$(git rev-parse --is-shallow-repository)" != false ]; then echo "the history is not complete: fetch it first"; return 1; fi
  verify "$NEW" "$F/dist" || return 1
  if [ -z "$(tool)" ] || [ -z "$(recorded)" ]; then echo "note: no hashes were compared, only the history"; fi
  PLAN=$(plan)
  if printf '%s\n' "$PLAN" | grep '^stop, '; then return 1; fi
  tracked "$PLAN" && committed "$PLAN"; }
```

How an edit of an installed file is found: the record and the files it lists have to be added by the same commit, no later commit may have changed them, and where the record has SHA-256 hashes the files have to match them, apart from line endings. **Not found**: an edit made before that commit, when the record has no hashes or no hash tool is there (`note: no hashes were compared`), or when the hashes were written down after the edit. Nor can the commands know that a person wrote a file the record names. That is why a person reads the plan.

1. **Check everything before writing.** It ends with `ready`; a `note:` may come before it. Without that word stop, write nothing and report what it printed.

   ```sh
   ready && echo ready
   ```

   - `there is a manifest`: this is the wrong procedure.
   - `stop, changed after the installation` or `stop, differs from the record`: someone edited an installed file. Show the person the difference: `git diff "$(base)" HEAD -- <path>`, or the file itself when Git does not have the earlier content.
     - The edit may be lost: the path goes into ACCEPT.
     - The edit must survive: save the difference, or the whole file, in the ignored `.graymoon/` folder, then put the path into ACCEPT. The file is replaced like the others, and step 5 applies the edit again, as an agent override or in a workspace skill. Only those two can carry one: an edit of another managed file is a proposal for the foundation. Tell the person so before they decide.
   - `stop, committed before the record`: Git cannot tell whether the file was edited before the record was written. Show the person its history with `git log -p -- <path>`; then as above.
   - `stop, in the record but not committed`: commit it, or let the person decide what happens to it.
   - `stop, not in the record`: the foundation delivers a path that belongs to the workspace here. The person decides; only a path the person gives up goes into ACCEPT.
   - `stop, the foundation delivers it`: a path cannot be in OWN and be delivered.
   - `stop, a link`, `not committed`, `ignored by Git`: settle it with the person first.
   - `the history is not complete`, `no committed record`, or an unusable manifest: see above, or get a complete clone or a clean foundation checkout.

2. **Show the plan and ask.** Nothing has been written so far. Show every line.

   ```sh
   ready && printf '%s\n' "$PLAN" | sort && echo "plan $(printf '%s\n' "$PLAN" | git hash-object --stdin)"
   ```

   - Go through **every** `remove` line with the person: it deletes the file. A record can also name files a person wrote, such as notes, a documentation map or the definition of a specialist. Say what each file that is not a plain copy of the old foundation holds. To keep a file put its path into OWN and run this step again; it is then listed as `own`.
   - Look through `left` and `own`: they stay. A file of the old installation that its record misses is among them, and so are untracked files.

   Stop until the person approves. The approval covers this list, which the `plan` hash in the last line identifies, and the workspace's own files in step 5, and nothing else.

3. **Write.** Put the approved `plan` hash in APPROVED. The block runs the checks again, and writes nothing unless they pass and the plan still has that hash. It notes each path in `.graymoon/engineering-created.txt` before touching it, and removes that log when it ends with `replaced`.

   ```sh
   APPROVED=""
   if ready && [ "$(printf '%s\n' "$PLAN" | git hash-object --stdin)" = "$APPROVED" ]; then
     mkdir -p .graymoon && : > "$MADE" &&
     printf '%s\n' "$PLAN" | ( while IFS= read -r line; do p=${line#*: }
       case "$line" in
         "add: "*) echo "add $p" >> "$MADE" && create "$F/dist/$p" "$p" || { echo "stopped, exists or failed: $p"; exit 1; };;
         "same: "*|"replace: "*) echo "replace $p" >> "$MADE" && cp "$F/dist/$p" "$p" || { echo "stopped, failed: $p"; exit 1; };;
         "remove: "*) echo "remove $p" >> "$MADE" && rm "$p" || { echo "stopped, failed: $p"; exit 1; };;
       esac; done ) &&
     echo "add .engineering/manifest.json" >> "$MADE" && create "$NEW" .engineering/manifest.json && rm "$MADE" && echo replaced
   else echo "nothing written"; fi
   ```

4. **Verify.** Only `verified` may appear, and before it `model:` lines of specialists the workspace already has. Then look at the files that were already there: a `.gitattributes` that is new may show one of the workspace's own files as modified. Show it to the person. A file listed as `same` can also show as modified while `git diff` is empty: only its line endings on disk changed.

   ```sh
   verify .engineering/manifest.json . && git status --short -- .claude .cursor .engineering
   ```

5. **Bring the workspace's own files along**, and show the person each change. The old content of a replaced or removed file is `git show HEAD:<path>`.

   - **profile.json** is written again from `.engineering/templates/profile.json`, as `.engineering/docs/profile.md` describes. Carry over what the workspace decided: repositories, providers, optionalSkills, tracker, domains, customSkills, specializations, workflowExtensions, instructionMigration, analysis and autonomyPolicy. Each entry keeps only the members the schema has. An old map of models per role is input for step 6, not a decision of its own. A migration entry for a file that no longer exists goes. `foundation` gets the version from `$F/foundation.json` and the revision from `git -C "$F" rev-parse HEAD`; when that checkout has uncommitted changes, stop: the revision would not name what was installed. Tell the person what was dropped. Check the result against `.engineering/schemas/profile.schema.json`.
   - **workspace-assessment.json** is brought to `.engineering/schemas/assessment.schema.json` in the same way.
   - **Specialists**: compare each with its base role in `.engineering/agents/` and with the templates in `.engineering/templates/agents/`, and adjust instructions, tools and skills by hand.
   - **Overrides**: apply the edits saved in step 1 again. A skill or tool the old installation gave a base agent and the new one does not (for example gm-tracker for the integrator) is an override too. Edit the agent file and name it in agentOverrides with the reason.
   - Search the workspace for references to removed paths and report them. Instructions and documents written by people are changed only when the person asks for it.

   Now put the paths of agentOverrides into KEEP, separated by spaces, here and in the first block, and check. It prints a `kept:` line for exactly those paths, a `model:` line for each of them and for each specialist, and `verified`.

   ```sh
   KEEP=""
   verify .engineering/manifest.json .
   ```

6. **Choose the models.** Follow the installed skill gm-model-selection (`.claude/skills/gm-model-selection/SKILL.md` or `.cursor/skills/gm-model-selection/SKILL.md`) up to Apply: it finds out which models each client in `providers` offers now, proposes the highest available one of each role's order, waits for the person's approval, and writes `models` in profile.json and the model line of every agent and specialist. Then run the check of step 5 again, with the same KEEP. It now also prints a `model:` line for each delivered agent that has a model; each `model:` line must be the one in profile.json, also those of overrides and specialists.

7. **Check the models** with the person, as gm-model-selection describes under Check. Record and report one outcome for each agent; one nobody checked is not checked.

8. **Review the diff** with the person: `git diff` for the replaced and removed files, and the new files that `git status --short` lists. Test the clients (`.engineering/docs/acceptance.md`), and commit through GrayMoon when the person asks for it. The person removes the foundation checkout. From now on UPDATE.md applies.

**After an interruption** the log is still there and nothing is committed. When the person agrees, this restores the files the log names from the last commit and removes the files step 3 added, only while they still have the delivered content. What could not be undone is reported and the log is kept.

```sh
if [ -f "$MADE" ] && whole "$NEW"; then
  ( ok=0
  while read -r what p; do if [ "$what" != add ]; then
    if linked "$p" || ! git restore --source=HEAD --worktree -- "$p"; then echo "not restored: $p"; ok=1; fi; fi; done < "$MADE"
  { list "$NEW"; echo "$(git hash-object --no-filters "$NEW") .engineering/manifest.json"; } | ( ok=0; while read -r h p; do
    if grep -qxF -e "add $p" "$MADE"; then undo "$h" "$p" || ok=1; fi; done; [ "$ok" = 0 ] ) || ok=1
  [ "$ok" = 0 ] ) && rm "$MADE" && echo undone || echo "log kept: $MADE"
else echo "nothing restored"; fi
```
