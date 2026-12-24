# Refresh workspace knowledge

Use gm-knowledge-refresh and .engineering/workflows/refresh.json (entrypoint /gm-refresh). The foundation checkout is not needed.

Work in a GrayMoon Feature; no work item is needed. The reading steps may run on the main checkouts, but nothing is written there: the Feature exists before the first change. When no recorded revision moved and nothing in the workspace files is stale, do steps 5 and 6, report that and stop: no Feature, no commit.

1. Compare the current revisions from gm_workspace_status with those recorded in .engineering/profile.json. Check the root and freshness of the code graph, find the changes with gm-impact, and verify them in source.
2. Update only the affected documents of the owning repositories, through gm-documentation.
3. Check every section of the profile and the assessment against its source, as gm-knowledge-refresh says, and propose changes to workspace-owned files: profile.json, workspace-assessment.json, specialist agents, workspace skills. In the assessment a finding that was resolved gets the disposition `done`, with the evidence of what resolved it and at which revision or date. In the profile set `state` of the instructionMigration entries (planned, partly-done, done) from the files as they are, and correct a reason that is no longer true. Record the compared revisions in the profile. Prepare the changed files in full and get them approved before anything is written in a repository, those of step 2 too. The lead then writes the approved proposal to `.graymoon/refresh/proposal.md`; .engineering/docs/work-items.md, Without a work item, says what it holds. Apply the files as they were approved.
4. Files listed in .engineering/manifest.json are managed: never edit them here. A change they need is a proposal for the foundation and arrives through UPDATE.md. The exceptions are the model line of an agent file, which only gm-model-selection writes (entrypoint /gm-models), and an agent the profile names in `agentOverrides`.
5. Compare `models` in the profile with what the clients offer now, as gm-model-selection describes under Find out and Propose. For a client without a command that lists its models ask the person, together with the proposal of step 3; report a client nobody answered for as not compared. Propose only: when a better model is available or a chosen one is gone, report it and point to /gm-models.
6. Check that the managed files are still the installed ones, from the workspace root (on Windows, in Git Bash), with the paths of `agentOverrides` in KEEP, separated by spaces. It prints `verified` with the number of entries, and before it only `kept:` lines and `model:` lines. Every agent file with a model has a `model:` line, also one in KEEP and a specialist, and each must agree with `models` in the profile; `none in line 4` means inherit. Without `verified` the check failed: report what it printed.

   ```sh
   KEEP=""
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
   verify .engineering/manifest.json .
   ```
7. Commit in the Feature and have the result reviewed. The test engineer writes `changed-files.txt` and `changes.patch` to `.graymoon/refresh/`, as .engineering/docs/work-items.md says for a workflow without a work item, and the delivery reviewer compares them with `proposal.md`. No file in that folder is ever committed.
8. Publish and merge the Feature with the last steps of the workflow. The push needs a work authorization that names push, or the person's explicit request; GrayMoon decides about the merge. Without a permission to push, stop, release the work authorization and report that the result is committed in the Feature and not delivered.

Keep approved policies and the profiles of open Features as they are.
