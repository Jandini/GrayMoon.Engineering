# Refresh workspace knowledge

Use gm-knowledge-refresh and .engineering/workflows/refresh.json (entrypoint /gm-refresh).

Work in a GrayMoon Feature; no work item is needed. The reading steps may run on the main checkouts, but nothing is written there: the Feature exists before the first change. When no recorded revision moved and nothing in the workspace files is stale, do steps 5 and 6, report that and stop: no Feature, no commit.

1. Compare the current revisions from gm_workspace_status with those recorded in .engineering/profile.json. Check the root and freshness of the code graph, find the changes with gm-impact, and verify them in source.
2. Update only the affected documents of the owning repositories, through gm-documentation.
3. Check every section of the profile and the assessment against its source, as gm-knowledge-refresh says, and propose changes to workspace-owned files: profile.json, workspace-assessment.json, specialist agents, workspace skills. Prepare the changed files in full and get them approved before anything is written in a repository, those of step 2 too. The lead then writes the approved proposal to `.graymoon/refresh/proposal.md`; .engineering/docs/work-items.md, Without a work item, says what it holds. Apply the files as they were approved.
4. Compare the instruction files with instructionMigration in the profile, as .engineering/docs/profile.md defines `state` for each action.
5. Compare `models` in the profile with what the client offers now, as gm-model-selection describes under Find out and Propose. Propose only, and point to /gm-models.
6. Check the pin: `foundation.version` in the profile is the version of the plugin that is loaded, `foundation.revision` is the commit in `extraKnownMarketplaces` of `.claude/settings.json`, and `enabledPlugins` names this release and no other. Report a difference; adopting another release is separate approved work.
7. Commit in the Feature and have the result reviewed. The test engineer writes `changed-files.txt` and `changes.patch` to `.graymoon/refresh/`, as .engineering/docs/work-items.md says for a workflow without a work item, and the delivery reviewer compares them with `proposal.md`. No file in that folder is ever committed.
8. Publish and merge the Feature with the last steps of the workflow. The push needs a work authorization that names push, or the person's explicit request; GrayMoon decides about the merge. Without a permission to push, stop, release the work authorization and report that the result is committed in the Feature and not delivered.

Keep approved policies and the profiles of open Features as they are.
