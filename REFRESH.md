# Refresh workspace knowledge

Use gm-knowledge-refresh and .engineering/workflows/refresh.json (entrypoint /gm-refresh). The foundation checkout is not needed.

1. Compare the current revisions from gm_workspace_status with those recorded in .engineering/profile.json. Check the root and freshness of the code graph, find the changes with gm-impact, and verify them in source.
2. Update only the affected documents of the owning repositories, through gm-documentation.
3. Propose changes to workspace-owned files: profile.json, workspace-assessment.json, specialist agents, workspace skills. Get them approved, then record the new revisions in the profile.
4. Files listed in .engineering/manifest.json are managed: never edit them here. A change they need is a proposal for the foundation and arrives through UPDATE.md. The exception is an agent the profile names in `agentOverrides`.
5. Check that the managed files are still the installed ones, from the workspace root (on Windows, in Git Bash), with the paths of `agentOverrides` in KEEP, separated by spaces. It prints `verified` with the number of entries, and before it only `kept:` lines. Without `verified` the check failed: report what it printed.

   ```sh
   KEEP=""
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
   verify .engineering/manifest.json .
   ```

Keep approved policies and the profiles of open Features as they are.
