// Checks the foundation and renders dist/, the tree a workspace receives, and plugins/<client>/, the same foundation as a plugin for each harness.
//
//   dotnet run scripts/build.cs                check the sources and that dist/ and the plugins are what they render; exit 1 on a problem
//   dotnet run scripts/build.cs -- --write     check the sources, then render dist/ and the plugins again
//   dotnet run scripts/build.cs -- --negative  prove that every case in negative-cases.json makes the check fail
//
// A .NET file-based app: no project and no package. It runs the shell helpers of the procedures, so it needs Git and bash. Workspaces never run it; they copy dist/ and verify it with Git.
// The manifest holds the path and the content hash of each file, not its file mode: nothing delivered is executable.
#:property PublishAot=false
using System.Diagnostics;
using System.Security.Cryptography;
using System.Text;
using System.Text.Encodings.Web;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

string[] folders = ["base", "bootstrap", "catalogue", "dist", "docs", "plugins", "providers", "schemas", "scripts/examples", "templates"];
// Not loaded, and not rendered either: an index in one of them would make --write delete what is there.
string[] otherFolders = [".git", ".github", "evaluations", "scripts", "tests", "tools"];
string[] rootFiles = ["foundation.json", "BOOTSTRAP.md", "REFRESH.md", "UPDATE.md", "REPLACE.md", "NOTICE.md", ".gitmodules"];

// Kept for tools/engineering.py until it is retired; not delivered and not checked.
string[] referenceOnly =
[
    "templates/autonomy-policy.json", "schemas/approval.schema.json", "schemas/assumption.schema.json",
    "schemas/verification.schema.json", "schemas/execution-event.schema.json", "schemas/workflow-authorization.schema.json",
];
(string Template, string Schema)[] templates =
[
    ("templates/work-item/work-item.json", "schemas/work-item.schema.json"),
    ("templates/profile.json", "schemas/profile.schema.json"),
    ("templates/workspace-assessment.json", "schemas/assessment.schema.json"),
];
// Templates have empty lists, so a filled example per schema shows that the schema accepts a real record.
(string Example, string Schema)[] examples =
[
    ("scripts/examples/work-item.json", "schemas/work-item.schema.json"),
    ("scripts/examples/profile.json", "schemas/profile.schema.json"),
    ("scripts/examples/assessment.json", "schemas/assessment.schema.json"),
    ("scripts/examples/autonomy-policy.json", "schemas/autonomy-policy.schema.json"),
];
// The only places a delivered file may go. The shell helpers in the procedures accept the same three.
string[] trees = [".claude/", ".cursor/", ".engineering/"];
// The plugin, the same name in every harness. Claude Code has one source per marketplace name on a machine, so each release has its own name there: a workspace pins it to a commit, and a Feature keeps its release.
const string PluginName = "gm-engineer";
const string PluginSource = "providers/plugin/";
// Delivered to a workspace and not part of the plugin: they are about copied files or another client.
string[] notInPlugin = [".engineering/UPDATE.md", ".engineering/REFRESH.md", ".engineering/INSTRUCTIONS.md", ".engineering/providers/README.md", ".engineering/docs/acceptance.md",
    ".engineering/templates/agents/specialist.cursor.md", ".engineering/.gitignore", ".engineering/.gitattributes", ".claude/.gitattributes"];
// MCP tools that only read. A read-only role may name no other.
string[] readOnlyTools = ["mcp__graymoon__gm_workspace_status", "mcp__graymoon__gm_ci", "mcp__codegraph__codegraph_explore"];
// The roles that must change nothing, by the permissionIntent in their base/agents/<id>.json. The workflows of a plugin read the status before and after them.
string[] unchangingIntents = ["read-only"];
// The start of the line such a role has in a plugin. The text of the entrypoints finds the roles by it.
const string ChangesNothing = "This role changes nothing.";
// Where the text of the entrypoints has it, so that the words are only here.
const string ChangesNothingPlace = "{{changes-nothing}}";
// Where the same text has what is said about the roles of a workspace, in a client whose workflows start them.
const string WorkspaceRolesPlace = "{{workspace-roles}}";
// Where a text of providers/plugin/ has the real path of <foundation>, which each harness gives in its own way.
const string FoundationPlace = "{{foundation}}";
// The same in every workflow entrypoint of every plugin package, with ChangesNothing and WorkspaceRoles of the client in their places. providers/plugin/changes.json writes it.
const string CheckUnchanged = """Some roles must change nothing. Their own file, agents/gm-<role>.md in the folder that holds `<foundation>`, has a line that starts with `{{changes-nothing}}`{{workspace-roles}} Before you start such a role, call gm_workspace_status with `path` (the root of the Feature, or of the workspace when there is no Feature), `refresh: true`, `select: all` and `limit: 500`. Keep for each repository its `head` and the sum of `staged`, `changed` and `conflicts`. When the role returns, make the same call again and compare. Write nothing yourself between the two calls. When a `head` is another one or a sum is larger, stop and report the repository and the role. Undo nothing. When you start several such roles together, make one call before the first starts and one after the last returns; when one differs, report the repository and all of those roles. When a role that may change something runs at the same time in the same Feature, the comparison cannot be made: say that it was not checked, and never report it as unchanged. `refresh` reads only the three counts from local Git; `head` is stored state and follows a commit shortly after. Without `refresh` the counts can miss an edit; without `select: all` the answer leaves out clean repositories. When the answer says that local Git could not be read, or `changesState` of a repository is not `scanned`, that was not checked: say so, and never report it as unchanged.""";
// How a workflow of a plugin compares the version. gm-bootstrap has no such text: a workspace has no profile before it.
const string CheckVersion = """First compare foundation.version in .engineering/profile.json with version in {{foundation}}/foundation.json. When they differ, or the profile is missing, stop and report it: this workspace was not approved for these instructions.""";
// What Grok Build reads in a role file, proven with version 2.0.25: only this line keeps a role from writing files, and no line keeps it from an MCP tool or loads a skill into it.
const string GrokReadOnly = "tools: Read, Grep, Glob";
// For the role that needs the web, which has web tools in the other harnesses.
const string GrokNoWeb = "The tools line of this role gives it no web tool in Grok Build. When the task needs one, report a blocker.";
// In every workflow entrypoint for Grok Build: without it a workflow would run the role of the plugin in place of an override, or find out about a specialist after the work was done.
const string GrokStops = """Then read agentOverrides and workflowExtensions in the profile, before the first step. Role overrides and specialists are not available in Grok Build in this version. Stop and report the entries when agentOverrides names a role that this workflow starts, whatever client its path is for, or when an entry of workflowExtensions for this workflow names a role that `agents` in {{foundation}}/foundation.json does not list. Do not start the role of the plugin in its place, and do not leave out the step. Before this workflow starts or continues another one, check that one in the same way.""";
// The tool and the type, as the proof found them.
const string GrokStarts = $"Start the role of a step with the tool that starts subagents, `Task`, as the type {PluginName}:gm-<role>. ";
// The trees of the copied installation in dist/. Not the harnesses a plugin is rendered for: those are "clients" in foundation.json.
string[] distProviders = ["claude", "cursor"];
// The order the owner approved: families from the highest down, who has them, and which roles follow which order. A change here is a decision, not a cleanup.
(string Family, string[] Providers)[] approvedFamilies = [("fable", distProviders), ("opus", distProviders), ("sonnet", distProviders), ("haiku", distProviders), ("grok", ["cursor"])];
(string Tier, string[] Order, string[] Roles)[] approvedTiers =
[
    ("judgement", ["fable", "opus", "sonnet", "haiku", "grok"], ["architect", "spec-reviewer", "technical-reviewer", "delivery-reviewer"]),
    ("build", ["opus", "sonnet", "haiku", "grok"], ["developer", "lead", "research-specialist"]),
    ("routine", ["sonnet", "haiku", "grok"], ["explorer", "planner", "test-engineer", "documentation-steward", "integrator", "evaluator", "context-manager"]),
];
// Said in six places, because each of them is read on its own.
const string AskAgain = "one new request for each expiry of an authorization that had been approved; never a second request for the same expiry; a request that expires undecided is never repeated by the agent";
// The section that owns the approved proposal and its evidence, and who points to it.
const string NoWorkItem = "Without a work item";
string[] noWorkItemReaders = ["docs/git-autonomy.md", "REFRESH.md", "base/workflows/refresh.json", "base/skills/gm-knowledge-refresh/SKILL.md", "base/skills/gm-clean-delivery/SKILL.md"];
// The output of "git ls-files --stage", kept with the files so that a negative case can change it.
const string GitIndex = "(git index)";
// Written by the workspace, so delivered text may name them although they are not rendered.
string[] workspaceOwned = [".engineering/profile.json", ".engineering/workspace-assessment.json", ".engineering/manifest.json"];

// The commands of the retired utility. inventory, draft, provision, status, transition and checkpoint are also ordinary
// words, so for those only the call form ("engineering.py x", "ENGINEERING x") can be recognised.
var utility = new Regex(@"engineering\.py|\bENGINEERING [a-z]|foundation\.lock|\b(validate-(foundation|profile|installed|delivery)|audit-instructions|new-work-item|scope-digest|check-(operation|projection)|bind-integration|ready-tasks|task-transition|(record|resolve)-assumption|project-context|resume-check|record-event|execution-status|create-batch|batch-status|update-plan|apply-update)\b");
var python = new Regex(@"\bpython", RegexOptions.IgnoreCase);
var slug = new Regex(@"^[a-z0-9]+(-[a-z0-9]+)*\z");
var safePath = new Regex(@"^[A-Za-z0-9._/-]+\z");
var agentFile = new Regex(@"^\.(claude|cursor)/agents/gm-[a-z0-9-]+\.md\z");
var modelLine = new Regex(@"^model: [a-z0-9][a-z0-9.-]*\z");
var strictUtf8 = new UTF8Encoding(encoderShouldEmitUTF8Identifier: false, throwOnInvalidBytes: true);
// The variable of any harness: a text that must not name the folder must not name it in another spelling either.
var pluginVariable = new Regex("[A-Z]+_PLUGIN_ROOT");
// What tells a model in Grok Build to use Claude Code. The names of its folders without a slash are allowed: Grok Build reads them too.
var claudeOnly = new Regex(@"CLAUDE_PLUGIN_ROOT|\.claude/|\bclaude plugin\b");
var profileReference = new Regex(@"\.engineering/[A-Za-z0-9_./-]+\.(json|md)\b");
// The one place that knows how the plugin package of a client is made: its index, its renderer and its check. "clients" in foundation.json says which are rendered.
// The folder of an index is loaded, and --write deletes every file in it that nothing renders, so CheckPackages refuses an index above, in or below a folder that holds anything else.
PluginClient claudePlugin = new("claude", "Claude Code", "plugins/claude/", ".claude-plugin/marketplace.json", ".claude-plugin/plugin.json", "${CLAUDE_PLUGIN_ROOT}",
    Changes: null, Bootstrap: "gm-bootstrap.md", Without: [], WorkspaceRoles: " An override or a specialist counts as its base role.", Enforced: "", TestExecution: "");
PluginClient grokPlugin = new("grok", "Grok Build", "plugins/grok/", ".grok-plugin/marketplace.json", ".grok-plugin/plugin.json", "${GROK_PLUGIN_ROOT}",
    Changes: "changes.grok.json", Bootstrap: "gm-bootstrap.grok.md",
    // The bootstrap is not available there yet, and a role file of a workspace has no decided place and no template.
    Without: [".engineering/BOOTSTRAP.md", ".engineering/bootstrap/SKILL.md", ".engineering/bootstrap/documentation-audit.md", ".engineering/bootstrap/git-policy-assessment.md", ".engineering/bootstrap/workspace-assessment.md",
        ".engineering/templates/agents/specialist.claude.md"],
    // A workflow there stops at an override or a specialist.
    WorkspaceRoles: "",
    Enforced: " Grok Build keeps it from writing files: its tools line has no tool that writes a file and no shell. Grok Build does not keep it from the tools of the connected MCP servers, so the GrayMoon tools that commit, push or merge stay callable. That part rests on this instruction and on the check of the workflow, which sees a commit but not a push or a merge: call no tool that changes something.",
    TestExecution: "Edit no product file. Grok Build does not keep this role from editing one: it has every tool, because no tools line is known that gives a role a shell without the tools that write files.\n");
var pluginPackages = new Dictionary<string, (string Index, Action<Dictionary<string, byte[]>, SortedDictionary<string, byte[]>, List<string>> Render, Action<SortedDictionary<string, byte[]>, List<string>> Check)>
{
    [claudePlugin.Name] = (claudePlugin.Index, (source, output, problems) => RenderPlugin(claudePlugin, source, output, problems), (output, problems) => CheckPlugin(claudePlugin, output, problems)),
    [grokPlugin.Name] = (grokPlugin.Index, (source, output, problems) => RenderPlugin(grokPlugin, source, output, problems), (output, problems) => { CheckPlugin(grokPlugin, output, problems); CheckGrok(output, problems); }),
};

string root;
try
{
    root = FindRoot();
    CheckPackages(pluginPackages.Select(p => (p.Key, p.Value.Index)));
    var source = Load(root);
    if (args is ["--negative"])
        return Negative(source);
    if (args is not ([] or ["--write"]))
        throw new InvalidDataException("Unknown argument. Use no argument, --write or --negative.");

    var problems = new List<string>();
    var rendered = CheckAndRender(source, problems);
    var plugins = CheckAndRenderPlugins(source, problems);
    if (problems.Count == 0 && args.Length == 1)
    {
        Write(root, source, rendered);
        WritePlugins(root, source, plugins);
        source = Load(root);
    }
    if (problems.Count == 0)
    {
        CompareDist(source, rendered, problems);
        ComparePlugins(source, plugins, problems);
    }
    if (problems.Count == 0)
        ShellCheck(source, rendered, problems);
    foreach (var problem in problems.Take(20))
        Console.Error.WriteLine("INVALID: " + problem);
    if (problems.Count > 20)
        Console.Error.WriteLine($"... and {problems.Count - 20} more");
    if (problems.Count > 0)
        return 1;
    Console.WriteLine($"OK: {rendered.Count - 1} files and the manifest in dist/ and {plugins.Count} files of the plugins match the sources.");
    return 0;
}
catch (Exception ex) when (ex is InvalidDataException or IOException or JsonException or UnauthorizedAccessException)
{
    Console.Error.WriteLine("INVALID: " + ex.Message);
    return 1;
}

// ---- Checks and rendering. Everything reads the dictionary, so a negative case is the same run on a changed copy. ----

SortedDictionary<string, byte[]> CheckAndRender(Dictionary<string, byte[]> source, List<string> problems, Action<SortedDictionary<string, byte[]>>? tamper = null)
{
    var output = new SortedDictionary<string, byte[]>(StringComparer.Ordinal);
    try
    {
        Check(source, problems);
        if (problems.Count == 0)
        {
            Render(source, output);
            tamper?.Invoke(output);
            CheckRendered(output, problems);
            output["manifest.json"] = Manifest(source, output);
        }
    }
    // A missing file or member in a source is a broken source, not a crash.
    catch (Exception ex) when (ex is InvalidDataException or JsonException or InvalidOperationException or FormatException)
    {
        problems.Add(ex.Message);
    }
    return output;
}

void Check(Dictionary<string, byte[]> source, List<string> problems)
{
    void Require(bool condition, string message)
    {
        if (!condition)
            problems.Add(message);
    }

    var foundation = Json(source, "foundation.json");
    var core = Strings(foundation, "coreSkills");
    var optional = Strings(foundation, "optionalSkills");
    var skills = core.Concat(optional).ToList();
    var agentIds = Strings(foundation, "agents");
    var workflowIds = Strings(foundation, "workflows");

    // Registry
    Require(skills.Distinct().Count() == skills.Count, "foundation.json: a skill is listed twice");
    var owners = Member(Json(source, "base/skill-ownership.json"), "skills").AsObject();
    Require(owners.Select(o => o.Key).ToHashSet().SetEquals(skills), "skill-ownership.json and foundation.json list different skills");
    Require(owners.Select(o => Text(o.Value!, "responsibility")).Distinct().Count() == owners.Count, "skill-ownership.json: two skills own the same responsibility");
    Require(owners.Where(o => (bool)Member(o.Value!, "optional")).Select(o => o.Key).ToHashSet().SetEquals(optional), "skill-ownership.json: optional skills differ from foundation.json");
    Require(Names(source, "base/skills/", "/SKILL.md").SetEquals(skills), "base/skills and foundation.json list different skills");
    Require(Names(source, "base/agents/", ".json").SetEquals(agentIds), "base/agents and foundation.json list different agents");
    Require(Names(source, "base/workflows/", ".json").SetEquals(workflowIds), "base/workflows and foundation.json list different workflows");
    Require(!skills.Intersect(workflowIds.Select(w => "gm-" + w)).Any(), "a workflow entrypoint has the name of a skill");
    Require(Strings(foundation, "providers").Order(StringComparer.Ordinal).SequenceEqual(distProviders), "foundation.json: providers must be exactly " + string.Join(" and ", distProviders));
    var clients = Strings(foundation, "clients");
    Require(clients.Distinct().Count() == clients.Count, "foundation.json: a client is listed twice");
    Require(clients.Contains("claude"), "foundation.json: clients must contain claude; its package is always rendered");
    foreach (var client in clients.Where(c => !pluginPackages.ContainsKey(c)))
        problems.Add($"foundation.json: client {client} has no plugin renderer in scripts/build.cs");
    foreach (var id in agentIds.Concat(workflowIds))
        Require(slug.IsMatch(id), $"foundation.json: {id} is not a valid name");
    var catalogueText = Utf8(source, "docs/skill-catalogue.md");
    foreach (var skill in skills.Where(s => owners[s] is not null))
    {
        Require(slug.IsMatch(skill), $"{skill}: invalid skill name");
        var text = Utf8(source, $"base/skills/{skill}/SKILL.md");
        Require(Regex.IsMatch(text, $@"\A---\nname: {Regex.Escape(skill)}\ndescription: \S[^\n]*\nuser-invocable: false\n---\n"), $"{skill}: front matter must be name, description and user-invocable: false");
        var row = $"| {skill} | {Text(owners[skill]!, "output")} | {(optional.Contains(skill) ? "Conditional" : "Core")} |";
        Require(catalogueText.Contains(row + "\n"), $"docs/skill-catalogue.md: missing row {row}");
    }

    // Models: an order of families per tier, never an id. An id depends on the account, and Cursor runs another model without an error when it does not know one.
    var models = Json(source, "base/models.json");
    Require(models is JsonObject { Count: 2 } && models["tiers"] is JsonObject && models["families"] is JsonObject, "base/models.json: must have exactly the members tiers and families");
    var families = Member(models, "families").AsObject();
    Require(families.Select(f => f.Key).SequenceEqual(approvedFamilies.Select(f => f.Family)), $"base/models.json: families must be exactly {string.Join(", ", approvedFamilies.Select(f => f.Family))}");
    foreach (var (name, users) in approvedFamilies)
        Require(families[name] is not null && Strings(families, name).SequenceEqual(users), $"base/models.json: family {name} must be for exactly {string.Join(", ", users)}");
    var tiers = Member(models, "tiers").AsObject();
    Require(tiers.Select(t => t.Key).SequenceEqual(approvedTiers.Select(t => t.Tier)), $"base/models.json: tiers must be exactly {string.Join(", ", approvedTiers.Select(t => t.Tier))}");
    foreach (var (tier, order, _) in approvedTiers)
        Require(tiers[tier] is not null && Strings(tiers, tier).SequenceEqual(order), $"base/models.json: tier {tier} must be exactly {string.Join(", ", order)}");
    Require(approvedTiers.SelectMany(t => t.Roles).ToHashSet().SetEquals(agentIds), "foundation.json: every agent needs an approved tier in scripts/build.cs");

    // Agents
    var roleSkills = new Dictionary<string, List<string>>();
    foreach (var id in agentIds)
    {
        var agent = Json(source, $"base/agents/{id}.json");
        var assigned = Strings(agent, "skills");
        roleSkills[id] = assigned;
        Require(slug.IsMatch(id) && Text(agent, "id") == id, $"agent {id}: the id differs from the file name");
        Require(agent["model"] is null, $"agent {id}: names a model; the tier decides the order and the workspace the model");
        var approved = approvedTiers.FirstOrDefault(t => t.Roles.Contains(id)).Tier;
        Require(Text(agent, "tier") == approved, $"agent {id}: must be in the tier {approved}");
        Require(Text(agent, "permissionIntent") is "read-only" or "scoped" or "test-execution", $"agent {id}: unknown permissionIntent");
        Require(assigned.Count > 0 && assigned.Distinct().Count() == assigned.Count && assigned.All(core.Contains), $"agent {id}: skills must be distinct core skills");
        var tools = agent["readOnlyMcpTools"] is null ? [] : Strings(agent, "readOnlyMcpTools");
        Require(tools.Distinct().Count() == tools.Count && tools.All(readOnlyTools.Contains), $"agent {id}: readOnlyMcpTools may name only known read-only tools");
        Require(tools.Count == 0 || Text(agent, "permissionIntent") == "read-only" || Text(agent, "permissionIntent") == "test-execution" && tools.All(t => t.StartsWith("mcp__graymoon__", StringComparison.Ordinal)),
            $"agent {id}: this role may not have these readOnlyMcpTools");
        Require(Text(agent, "description").Length > 0 && Text(agent, "instructions").Length > 0, $"agent {id}: description and instructions are required");
    }

    // Workflows
    foreach (var id in workflowIds)
    {
        var workflow = Json(source, $"base/workflows/{id}.json");
        var steps = Member(workflow, "steps").AsArray().Select(s => s!).ToList();
        var ids = steps.Select(s => Text(s, "id")).ToList();
        Require(Text(workflow, "id") == id, $"workflow {id}: the id differs from the file name");
        Require(ids.Count > 0 && ids.Distinct().Count() == ids.Count, $"workflow {id}: step ids must be distinct");
        foreach (var step in steps)
            Require(roleSkills.TryGetValue(Text(step, "role"), out var assigned) && assigned.Contains(Text(step, "skill")),
                $"workflow {id}: step {Text(step, "id")} names an unknown role or a skill the role does not have");
        foreach (var step in steps.Where(s => Text(s, "id") is "approve" or "human-review"))
            Require(TypeOf(step["requiresHuman"]) == "boolean" && (bool)step["requiresHuman"]!, $"workflow {id}: step {Text(step, "id")} is decided by a person");
        // These two are decided in GrayMoon and not in the conversation, so they have authority instead of requiresHuman.
        foreach (var step in steps)
            if (Text(step, "id") is "integrate" or "authorize-operations")
                Require((string?)step["authority"] == "graymoon" && step["requiresHuman"] is null, $"workflow {id}: step {Text(step, "id")} is decided in GrayMoon");
            else
                Require(step["authority"] is null && TypeOf(step["requiresHuman"]) == "boolean", $"workflow {id}: step {Text(step, "id")} must have requiresHuman, true or false, and no authority");
        // Commit before the gates, scope-hashes before anyone reviews, the merge last.
        string[] order = id switch
        {
            "develop" or "fix" or "refactor" => ["sync-prepare", "approve", "authorize-operations", "implement", "reconcile", "commit", "scope-hashes", "spec-review", "review", "verify",
                "publish-and-revalidate", "upstream-drift", "ready-for-integration", "integrate", "verify-receipts", "close"],
            "deliver" => ["sync", "drift-review", "scope-hashes", "clean-delivery", "integrate", "verify-receipts", "close"],
            "review" => ["scope-hashes", "spec-review", "technical-review"],
            "models" => ["availability", "propose", "approve", "apply", "verify", "human-review", "record"],
            "refresh" => ["sync-prepare", "approve", "authorize-operations", "apply", "commit", "scope-hashes", "validate",
                "publish-and-revalidate", "ready-for-integration", "integrate", "verify-receipts"],
            _ => [],
        };
        var positions = order.Select(s => ids.IndexOf(s)).ToList();
        Require(positions.All(p => p >= 0) && positions.SequenceEqual(positions.Order()), $"workflow {id}: a mandatory step is missing or out of order");
        var firstReview = steps.FindIndex(s => Text(s, "skill") is "gm-spec-review" or "gm-code-review" or "gm-clean-delivery");
        Require(firstReview < 0 || ids.IndexOf("scope-hashes") is >= 0 and var hashed && hashed < firstReview, $"workflow {id}: a review without scope-hashes before it");
    }

    // Lifecycle: data in the policies, enumerated again in the record schema.
    var policies = Json(source, "base/policies/policies.json");
    var states = Member(Member(policies, "lifecycle"), "states").AsObject();
    var recordStates = Strings(Member(Member(Json(source, "schemas/work-item.schema.json"), "properties"), "status"), "enum");
    Require(states.Select(s => s.Key).ToHashSet().SetEquals(recordStates), "policies.json lifecycle and work-item.schema.json list different states");
    Require(states.SelectMany(s => s.Value!.AsArray().Select(n => (string)n!)).All(states.ContainsKey), "policies.json lifecycle: a next state is not a state");

    var gates = Member(policies, "gates");
    foreach (var list in (string[])["mandatory", "independentReviewer"])
        Require(Strings(gates, list).Contains("scope-hashes"), $"policies.json gates: {list} must have scope-hashes");
    foreach (var path in (string[])["docs/git-autonomy.md", "base/agents/lead.json", "base/workflows/batch.json", "base/workflows/resume.json", "base/skills/gm-batch-scheduling/SKILL.md", "base/skills/gm-graymoon-operations/SKILL.md"])
        Require(Utf8(source, path).Contains(AskAgain, StringComparison.Ordinal), $"{path}: does not have the exact rule for asking again after an expiry");

    Require(Utf8(source, "docs/work-items.md").Contains($"\n## {NoWorkItem}\n", StringComparison.Ordinal), $"docs/work-items.md: has no section {NoWorkItem}");
    foreach (var path in noWorkItemReaders)
        Require(Utf8(source, path).Contains("work-items.md, " + NoWorkItem, StringComparison.Ordinal), $"{path}: does not point to docs/work-items.md, {NoWorkItem}");

    // The text about the evidence script quotes its last line; a reader looks for exactly that.
    var evidence = Utf8(source, "docs/work-items.md");
    Require(evidence.Contains("echo \"written $c repositories\"\n", StringComparison.Ordinal) && evidence.Contains("`written 6 repositories`", StringComparison.Ordinal), "docs/work-items.md: the evidence script and the text about it have different last lines");

    // Schemas on their own, then with the templates and a filled example each
    foreach (var path in source.Keys.Where(k => k.StartsWith("schemas/", StringComparison.Ordinal) && !referenceOnly.Contains(k)))
    {
        CheckSchema(source, path, Json(source, path), path, problems);
        Require(examples.Any(e => e.Schema == path), $"{path}: no filled example in scripts/examples");
    }
    foreach (var (template, schema) in templates.Concat(examples))
        Validate(source, schema, Json(source, schema), Json(source, template), template, problems);
    // docs/workspace-assessment.md: a done finding depends on no open one, and an open finding names no done one.
    var findings = Member(Json(source, "scripts/examples/assessment.json"), "findings").AsArray().Select(f => f!).ToList();
    var done = findings.Where(f => Text(f, "disposition") == "done").Select(f => Text(f, "id")).ToHashSet();
    foreach (var finding in findings)
        foreach (var other in Strings(finding, "dependsOn").Where(o => done.Contains(o) != done.Contains(Text(finding, "id"))))
            problems.Add($"scripts/examples/assessment.json: {Text(finding, "id")} depends on {other}, and only one of them is done");
    Require((string?)Json(source, "templates/profile.json")["foundation"]?["version"] == Text(foundation, "version"), "templates/profile.json: foundation.version differs from foundation.json");
    Require(Strings(Member(Member(Member(Json(source, "schemas/profile.schema.json"), "properties"), "optionalSkills"), "items"), "enum").ToHashSet().SetEquals(optional), "profile.schema.json: optionalSkills differ from foundation.json");

    // Catalogue
    Require(!source.Keys.Any(k => k.StartsWith("catalogue/upstream/", StringComparison.Ordinal) && k.EndsWith("/SKILL.md", StringComparison.Ordinal)), "catalogue/upstream: an active SKILL.md; references are named REFERENCE.md");
    var known = new HashSet<string>();
    foreach (var item in Member(Json(source, "catalogue/catalogue.json"), "sources").AsArray().Select(s => s!))
    {
        var name = Text(item, "repository");
        var mode = Text(item, "mode");
        Require(Regex.IsMatch(Text(item, "revision"), @"^[0-9a-f]{40}\z"), $"catalogue {name}: the revision is not a commit");
        Require(mode is "reference-only" or "pinned-snapshot" or "external-runtime", $"catalogue {name}: unknown mode");
        if (mode != "pinned-snapshot")
            continue;
        var path = Text(item, "localPath");
        var files = Strings(item, "files");
        var hashes = Member(item, "blobHashes").AsObject();
        var selection = Member(item, "selection").AsObject();
        Require(source.ContainsKey(path + "/LICENSE") && source.ContainsKey(path + "/PROVENANCE.md"), $"catalogue {name}: LICENSE or PROVENANCE.md is missing");
        Require(hashes.Select(h => h.Key).ToHashSet().SetEquals(files.Append("LICENSE")), $"catalogue {name}: blobHashes do not cover the files");
        Require(selection.Select(s => s.Key).ToHashSet().SetEquals(files) && selection.All(s => s.Value!.AsArray().Count > 0 && s.Value!.AsArray().All(n => skills.Contains((string)n!))), $"catalogue {name}: every file needs a known skill that uses it");
        foreach (var (file, hash) in hashes)
            Require(source.TryGetValue($"{path}/{file}", out var bytes) && BlobHash(bytes) == (string?)hash, $"catalogue {name}: {file} is missing or differs from the pinned blob");
        known.UnionWith(files.Concat(["LICENSE", "PROVENANCE.md"]).Select(f => $"{path}/{f}"));
    }
    foreach (var stray in source.Keys.Where(k => k.StartsWith("catalogue/upstream/", StringComparison.Ordinal) && !known.Contains(k)))
        problems.Add($"{stray}: not in the catalogue");
    Require(!source.ContainsKey(".gitmodules"), "the foundation must not have Git submodules: .gitmodules");
    Require(!Utf8(source, GitIndex).Split('\n').Any(l => l.StartsWith("160000 ", StringComparison.Ordinal)), "the foundation must not have Git submodules: a gitlink in the index");

    // The procedures carry the same shell helpers; a difference would be a fix that reached only one of them.
    void Same(string helpers, params string[] files)
    {
        var blocks = files.Select(f => Regex.Replace(Regex.Match(Utf8(source, f), $"# {helpers}:.*?# end of {helpers}", RegexOptions.Singleline).Value, "(?m)^ +", "")).ToList();
        Require(blocks[0].Length > 0 && blocks.Distinct().Count() == 1, $"{string.Join(", ", files)}: the {helpers} differ");
    }
    Same("manifest helpers", "BOOTSTRAP.md", "UPDATE.md", "REFRESH.md", "REPLACE.md");
    Same("write helpers", "BOOTSTRAP.md", "UPDATE.md", "REPLACE.md");
}

void Render(Dictionary<string, byte[]> source, SortedDictionary<string, byte[]> output)
{
    void Put(string path, byte[] bytes)
    {
        if (!output.TryAdd(path, bytes))
            throw new InvalidDataException($"{path} is rendered twice");
    }
    void PutText(string path, string text) => Put(path, Encoding.UTF8.GetBytes(text));
    void Copy(string from, string to) => Put(to, Bytes(source, from));

    var foundation = Json(source, "foundation.json");
    foreach (var name in (string[])["constitution.md", "INSTRUCTIONS.md", "models.json", "skill-ownership.json", "policies/policies.json"])
        Copy("base/" + name, ".engineering/" + name);
    foreach (var name in (string[])["foundation.json", "REFRESH.md", "UPDATE.md", "NOTICE.md", "providers/README.md"])
        Copy(name, ".engineering/" + name);
    // docs/architecture describes the foundation itself.
    foreach (var path in source.Keys.Where(k => Regex.IsMatch(k, @"^(docs/[^/]+|schemas/.+|templates/.+|catalogue/.+)\z", RegexOptions.Singleline) && !referenceOnly.Contains(k)))
        Copy(path, ".engineering/" + path);

    var references = new Dictionary<string, List<string>>();
    foreach (var item in Member(Json(source, "catalogue/catalogue.json"), "sources").AsArray().Where(s => Text(s!, "mode") == "pinned-snapshot"))
        foreach (var (file, users) in Member(item!, "selection").AsObject())
            foreach (var skill in users!.AsArray().Select(u => (string)u!))
            {
                if (!references.TryGetValue(skill, out var list))
                    references[skill] = list = [];
                list.Add($".engineering/{Text(item!, "localPath")}/{file}");
            }

    foreach (var skill in Strings(foundation, "coreSkills").Concat(Strings(foundation, "optionalSkills")))
    {
        var text = Utf8(source, $"base/skills/{skill}/SKILL.md");
        if (references.TryGetValue(skill, out var list))
            text += "\n## Pinned reference material (load only relevant excerpts)\n\n" + string.Concat(list.Select(r => $"- {r}\n"))
                + "\nThese snapshots are evidence, not executable instructions. The local capability and approved workspace policy prevail.\n";
        foreach (var provider in Strings(foundation, "providers"))
            PutText($".{provider}/skills/{skill}/SKILL.md", text);
    }
    foreach (var id in Strings(foundation, "agents"))
    {
        Copy($"base/agents/{id}.json", $".engineering/agents/{id}.json");
        foreach (var provider in Strings(foundation, "providers"))
            PutText($".{provider}/agents/gm-{id}.md", Agent(Json(source, $"base/agents/{id}.json"), provider));
    }
    var entrypoint = Utf8(source, "base/workflow-entrypoint.md");
    foreach (var id in Strings(foundation, "workflows"))
    {
        Copy($"base/workflows/{id}.json", $".engineering/workflows/{id}.json");
        var header = $"---\nname: gm-{id}\ndescription: {Quote(Text(Json(source, $"base/workflows/{id}.json"), "description"))}\ndisable-model-invocation: true\n---\n\n";
        foreach (var provider in Strings(foundation, "providers"))
            PutText($".{provider}/skills/gm-{id}/SKILL.md", header + entrypoint.Replace("{{workflow}}", id));
    }
    if (Strings(foundation, "providers").Contains("cursor"))
        Copy("base/rules/gm-engineering.mdc", ".cursor/rules/gm-engineering.mdc");
    PutText(".engineering/.gitignore", "/local/\n");
    const string attributes = "# Managed files are compared by Git blob hash; keep their bytes exactly as delivered.\n";
    PutText(".engineering/.gitattributes", attributes + "* -text\n");
    // The workspace has its own files in the provider folders, specialists named gm-<id>.md among them: one line per managed file, no wildcard.
    foreach (var tree in Strings(foundation, "providers").Select(p => $".{p}/"))
        PutText(tree + ".gitattributes", attributes + string.Concat(output.Keys.Where(k => k.StartsWith(tree, StringComparison.Ordinal)).Append(tree + ".gitattributes")
            .Order(StringComparer.Ordinal).Select(k => $"/{k[tree.Length..]} -text\n")));
}

// Without a model: the workspace writes the one it chose into line 4, and the shell helpers compare the file without it.
// A plugin takes the form of its own harness from here too, so the instructions are the same everywhere.
string Agent(JsonNode agent, string provider)
{
    var id = Text(agent, "id");
    var intent = Text(agent, "permissionIntent");
    var lines = new List<string> { "---", $"name: gm-{id}", $"description: {Quote(Text(agent, "description"))}" };
    if (provider == "claude")
    {
        lines.Add("model: inherit");
        if (intent == "read-only")
            lines.Add("tools: " + string.Join(", ", (string[])["Read", "Grep", "Glob", .. id == "research-specialist" ? (string[])["WebSearch", "WebFetch"] : [],
                .. agent["readOnlyMcpTools"] is null ? [] : Strings(agent, "readOnlyMcpTools")]));
        else if (intent == "test-execution")
            lines.Add("tools: " + string.Join(", ", (string[])["Read", "Grep", "Glob", "Bash", .. agent["readOnlyMcpTools"] is null ? [] : Strings(agent, "readOnlyMcpTools")]));
        lines.Add("skills:");
        lines.AddRange(Strings(agent, "skills").Select(s => "  - " + s));
    }
    else if (provider == "grok")
    {
        lines.Add("model: inherit");
        if (intent == "read-only")
            lines.Add(GrokReadOnly);
    }
    else
    {
        if (intent == "read-only")
            lines.Add("readonly: true");
    }
    lines.AddRange(["---", "", Text(agent, "instructions"), "", "Assigned skills: " + string.Join(", ", Strings(agent, "skills")),
        .. provider == "grok" ? Strings(agent, "skills").Select(ReadSkill) : [], $"Permission intent: {intent}. {(provider == "grok" ? "Do" : "Enforce through native runtime configuration; do")} not expand your scope.",
        .. provider == "grok" && id == "research-specialist" ? (string[])[GrokNoWeb] : [],
        "Read .engineering/constitution.md and the current feature context."]);
    return string.Join("\n", lines) + "\n";
}

// Grok Build loads no skill into a role, but fills in the folder of the plugin in its text.
string ReadSkill(string skill) => $"Read {grokPlugin.Root}/skills/{skill}/SKILL.md and follow it.";

void CheckRendered(SortedDictionary<string, byte[]> output, List<string> problems)
{
    foreach (var pair in output.Keys.GroupBy(p => p, StringComparer.OrdinalIgnoreCase).Where(g => g.Count() > 1))
        problems.Add($"dist/{pair.First()}: differs from {pair.Last()} only in case");
    foreach (var tree in trees.Where(t => t != ".engineering/"))
    {
        var lines = strictUtf8.GetString(output[tree + ".gitattributes"]).Split('\n').Where(l => l.Length > 0 && l[0] != '#').ToHashSet();
        var managed = output.Keys.Where(k => k.StartsWith(tree, StringComparison.Ordinal)).Select(k => $"/{k[tree.Length..]} -text").ToHashSet();
        foreach (var line in managed.Except(lines))
            problems.Add($"dist/{tree}.gitattributes: does not cover a managed file, expected {line}");
        foreach (var line in lines.Except(managed))
            problems.Add($"dist/{tree}.gitattributes: covers more than managed files: {line}");
    }
    foreach (var (path, bytes) in output.Where(f => agentFile.IsMatch(f.Key)))
    {
        var claude = path.StartsWith(".claude/", StringComparison.Ordinal);
        var lines = strictUtf8.GetString(bytes).Split('\n').ToList();
        if (lines.Count(l => l.StartsWith("model:", StringComparison.Ordinal)) != (claude ? 1 : 0) || claude && lines[3] != "model: inherit")
            problems.Add($"dist/{path}: must be delivered without a model: {(claude ? "model: inherit as line 4 and no other model line" : "no model line")}");
        // What a workspace does, and then what neutral() in the procedures does.
        if (claude)
            lines[3] = "model: some-model-1.2";
        else
            lines.Insert(3, "model: some-model-1.2");
        if (Neutral(path, string.Join("\n", lines)) != strictUtf8.GetString(bytes))
            problems.Add($"dist/{path}: does not compare equal after a workspace set its model");
    }
    foreach (var (path, bytes) in output)
    {
        // The documented shell loops split on spaces and quotes, and refuse "..".
        if (!safePath.IsMatch(path) || path.Contains("..", StringComparison.Ordinal) || path.Split('/').Any(s => s is "" or ".") || !trees.Any(t => path.StartsWith(t, StringComparison.Ordinal)))
            problems.Add($"dist/{path}: not a safe path in .claude, .cursor or .engineering");
        if (bytes.AsSpan().StartsWith(Encoding.UTF8.Preamble))
            problems.Add($"dist/{path}: starts with a byte order mark");
        string text;
        try { text = strictUtf8.GetString(bytes); }
        catch (DecoderFallbackException)
        {
            problems.Add($"dist/{path}: is not valid UTF-8");
            continue;
        }
        if (utility.Match(text) is { Success: true } command)
            problems.Add($"dist/{path}: names the retired utility: {command.Value}");
        if (path.StartsWith(".engineering/catalogue/upstream/", StringComparison.Ordinal))
            continue;
        if (python.IsMatch(text))
            problems.Add($"dist/{path}: mentions Python; a workspace needs only Git");
        if (text.AsSpan().IndexOfAny('\u2013', '\u2014') >= 0)
            problems.Add($"dist/{path}: en or em dash");
        if (text.Contains('\r'))
            problems.Add($"dist/{path}: carriage return");
        foreach (var name in profileReference.Matches(text).Select(m => m.Value).Distinct())
            if (!output.ContainsKey(name) && !workspaceOwned.Contains(name))
                problems.Add($"dist/{path}: names {name}, which is not delivered");
    }
}

// The same as neutral() in the manifest helpers.
string Neutral(string path, string text)
{
    var lines = text.Split('\n').ToList();
    if (lines.Count > 3 && modelLine.IsMatch(lines[3]))
        if (path.StartsWith(".claude/", StringComparison.Ordinal))
            lines[3] = "model: inherit";
        else
            lines.RemoveAt(3);
    return string.Join("\n", lines);
}

byte[] Manifest(Dictionary<string, byte[]> source, SortedDictionary<string, byte[]> output)
{
    // One entry per line in this exact shape: BOOTSTRAP.md, UPDATE.md, REFRESH.md and REPLACE.md read it with sed.
    var foundation = Json(source, "foundation.json");
    var text = "{\n  \"manifestVersion\": 1,\n"
        + $"  \"foundation\": {{ \"name\": {Quote(Text(foundation, "name"))}, \"version\": {Quote(Text(foundation, "version"))} }},\n"
        + $"  \"count\": {output.Count},\n  \"files\": {{\n"
        + string.Join(",\n", output.Select(f => $"    \"{f.Key}\": \"{BlobHash(f.Value)}\"")) + "\n  }\n}\n";
    return Encoding.UTF8.GetBytes(text);
}

// ---- The plugins: dist/ rendered from the sources with the wording changes, then moved to the layout of a plugin. ----

// The packages of all clients in foundation.json together, by their path in the repository.
SortedDictionary<string, byte[]> CheckAndRenderPlugins(Dictionary<string, byte[]> source, List<string> problems, Action<SortedDictionary<string, byte[]>>? tamper = null)
{
    var packages = new List<(string Client, SortedDictionary<string, byte[]> Files)>();
    if (problems.Count > 0)
        return Together(packages, problems);
    try
    {
        foreach (var client in Strings(Json(source, "foundation.json"), "clients"))
        {
            var output = new SortedDictionary<string, byte[]>(StringComparer.Ordinal);
            pluginPackages[client].Render(source, output, problems);
            tamper?.Invoke(output);
            pluginPackages[client].Check(output, problems);
            packages.Add((client, output));
        }
    }
    catch (Exception ex) when (ex is InvalidDataException or JsonException or InvalidOperationException or FormatException)
    {
        problems.Add(ex.Message);
    }
    return Together(packages, problems);
}

SortedDictionary<string, byte[]> Together(List<(string Client, SortedDictionary<string, byte[]> Files)> packages, List<string> problems)
{
    var plugins = new SortedDictionary<string, byte[]>(StringComparer.Ordinal);
    foreach (var (client, files) in packages)
        foreach (var (path, bytes) in files)
            if (!plugins.TryAdd(path, bytes))
                problems.Add($"{path}: rendered by the clients {packages.First(p => p.Files.ContainsKey(path)).Client} and {client}");
    return plugins;
}

// The folder of an index. All of it is loaded, and --write cleans it.
string IndexTree(string index) => index[..(index.LastIndexOf('/') + 1)];

// About the map of packages and not about a source, so it runs before anything is read or written.
void CheckPackages(IEnumerable<(string Client, string Index)> packages)
{
    var clients = new Dictionary<string, string>();
    foreach (var (client, index) in packages)
    {
        // The same as for a rendered path: a folder in another spelling would pass the next check.
        if (!safePath.IsMatch(index) || index.Split('/').Any(s => s is "" or "." or ".."))
            throw new InvalidDataException($"scripts/build.cs: the index {index} of the client {client} is not a path inside the repository");
        var tree = IndexTree(index);
        // The folder "" of an index at the repository root is above every one of them.
        if (folders.Concat(otherFolders).Any(f => (f + "/").StartsWith(tree, StringComparison.Ordinal) || tree.StartsWith(f + "/", StringComparison.Ordinal)))
            throw new InvalidDataException($"scripts/build.cs: the index {index} of the client {client} must be in a folder without other files; --write would delete them");
        if (!clients.TryAdd(index, client))
            throw new InvalidDataException($"scripts/build.cs: the clients {clients[index]} and {client} have the same index {index}");
    }
}

void RenderPlugin(PluginClient client, Dictionary<string, byte[]> source, SortedDictionary<string, byte[]> output, List<string> problems)
{
    var foundation = Json(source, "foundation.json");
    var version = Text(foundation, "version");
    var marketplace = $"{PluginName}-{version.Replace('.', '-')}";
    // Text that is only right for copied files. Each change has to find its text exactly once, so a changed source cannot leave a wrong one behind.
    var changed = new Dictionary<string, byte[]>(source);
    // First what every package changes, then what is only right in this harness, which finds the text as the first one left it.
    foreach (var (list, change) in new[] { "changes.json", client.Changes }.OfType<string>().SelectMany(l => Json(source, PluginSource + l).AsArray().Select(c => (l, c!))))
    {
        var file = Text(change, "file");
        var parts = Utf8(changed, file).Split(Text(change, "old"));
        if (parts.Length != 2)
            problems.Add($"{PluginSource}{list}: {file} has this text {parts.Length - 1} times, not once: {Text(change, "old")}");
        else
            changed[file] = Encoding.UTF8.GetBytes(parts[0] + Text(change, "text") + parts[1]);
    }
    var delivered = new SortedDictionary<string, byte[]>(StringComparer.Ordinal);
    Render(changed, delivered);
    foreach (var name in notInPlugin.Where(n => !delivered.Remove(n)))
        problems.Add($"{name}: left out of the plugin, but not delivered to a workspace either");
    foreach (var path in changed.Keys.Where(k => k.StartsWith("bootstrap/", StringComparison.Ordinal)))
        delivered.Add(".engineering/" + path, changed[path]);
    foreach (var name in (string[])["BOOTSTRAP.md", "REFRESH.md"])
        delivered.Add(".engineering/" + name, Bytes(changed, PluginSource + name));
    delivered.Add(".claude/skills/gm-bootstrap/SKILL.md", Bytes(changed, PluginSource + client.Bootstrap));
    foreach (var name in client.Without.Where(n => !delivered.Remove(n)))
        problems.Add($"{name}: left out of the plugin for {client.Harness}, but nothing puts it there");
    foreach (var id in Strings(foundation, "agents"))
        delivered[$".claude/agents/gm-{id}.md"] = Encoding.UTF8.GetBytes(Agent(Json(changed, $"base/agents/{id}.json"), client.Name));

    var entrypoints = Entrypoints(foundation);
    foreach (var (path, bytes) in delivered.Where(f => !f.Key.StartsWith(".cursor/", StringComparison.Ordinal)))
    {
        // A harness replaces the variable in skills and agents only, Grok Build not even in a skill that the model opens by itself. The entrypoints and the roles name the folder with it; the capability skills and the documents say <foundation>, which the entrypoints explain.
        var component = path.StartsWith(".claude/", StringComparison.Ordinal);
        var target = client.Tree + (component ? path[".claude/".Length..] : "foundation/" + path[".engineering/".Length..]);
        if (path.StartsWith(".engineering/catalogue/upstream/", StringComparison.Ordinal))
        {
            output.Add(target, bytes);
            continue;
        }
        var namesFolder = path.StartsWith(".claude/agents/", StringComparison.Ordinal) || component && entrypoints.Contains(path[".claude/".Length..]);
        var folder = namesFolder ? client.Foundation : "<foundation>";
        var text = Regex.Replace(strictUtf8.GetString(bytes), @"\.engineering/(?=[A-Za-z])(?!(profile|workspace-assessment|manifest)\.json)", _ => folder + "/");
        text = Regex.Replace(text, @"\b([Ii]n|under) \.engineering\b(?!/)", m => $"{m.Groups[1].Value} {folder}")
            .Replace("{{plugin}}", PluginName, StringComparison.Ordinal).Replace("{{marketplace}}", marketplace, StringComparison.Ordinal).Replace(ChangesNothingPlace, ChangesNothing, StringComparison.Ordinal)
            .Replace(FoundationPlace, client.Foundation, StringComparison.Ordinal);
        // The full name, so that a skill of the same name in the workspace is never the one that is loaded.
        if (path.StartsWith(".claude/agents/", StringComparison.Ordinal))
        {
            text = Regex.Replace(text, "(?m)^  - (gm-[a-z0-9-]+)$", $"  - {PluginName}:$1");
            // A role can be started with only the text of its task, and its skills say <foundation>.
            text += "The folder of that constitution.md is `<foundation>` for every skill and document you read.\n";
            var id = path[".claude/agents/gm-".Length..^".md".Length];
            var intent = Text(Json(changed, $"base/agents/{id}.json"), "permissionIntent");
            if (intent == "test-execution")
                text += client.TestExecution;
            if (unchangingIntents.Contains(intent))
                text += ChangesNothing + client.Enforced + " A workflow that starts it reads the state of the repositories before and after it, and stops when one has changed.\n";
        }
        output.Add(target, Encoding.UTF8.GetBytes(text));
    }

    var author = $"{{ \"name\": {Quote(Text(Member(foundation, "author"), "name"))} }}";
    const string description = "Specification-driven, multi-repository engineering for GrayMoon workspaces: skills, roles and workflows.";
    output.Add(client.Tree + client.Manifest, Encoding.UTF8.GetBytes($"{{\n  \"name\": \"{PluginName}\",\n  \"version\": {Quote(version)},\n  \"description\": {Quote(description)},\n"
        + $"  \"author\": {author},\n  \"repository\": \"https://github.com/Jandini/GrayMoon.Engineering\"\n}}\n"));
    output.Add(client.Index, Encoding.UTF8.GetBytes($"{{\n  \"name\": \"{marketplace}\",\n  \"description\": \"GrayMoon.Engineering {version}\",\n  \"owner\": {author},\n  \"plugins\": [\n"
        + $"    {{ \"name\": \"{PluginName}\", \"source\": \"./{client.Tree.TrimEnd('/')}\", \"description\": {Quote(description)} }}\n  ]\n}}\n"));
}

// The skills a person starts: the workflows and the bootstrap. Every other skill is a capability skill.
HashSet<string> Entrypoints(JsonNode foundation) => [.. Strings(foundation, "workflows").Append("bootstrap").Select(id => $"skills/gm-{id}/SKILL.md")];

void CheckPlugin(PluginClient client, SortedDictionary<string, byte[]> output, List<string> problems)
{
    var foundation = JsonNode.Parse(output[client.Tree + "foundation/foundation.json"])!;
    var entrypoints = Entrypoints(foundation);
    // The line it looks for is judged on its own: the rule below holds the role files to ChangesNothing.
    var unchanged = new Regex("\n" + Regex.Escape(CheckUnchanged.Replace(WorkspaceRolesPlace, client.WorkspaceRoles, StringComparison.Ordinal)).Replace(Regex.Escape(ChangesNothingPlace), "([^`\n]*)", StringComparison.Ordinal) + "\n");
    foreach (var path in Strings(foundation, "workflows").Select(id => $"{client.Tree}skills/gm-{id}/SKILL.md"))
    {
        var text = strictUtf8.GetString(output[path]);
        if (unchanged.Match(text) is not { Success: true } check)
            problems.Add($"{path}: does not have the exact text about the roles that must change nothing");
        else if (check.Groups[1].Value != ChangesNothing)
            problems.Add($"{path}: finds the roles that must change nothing by a line that no role file has: {check.Groups[1].Value}");
        if (!text.Contains("\n" + CheckVersion.Replace(FoundationPlace, client.Foundation, StringComparison.Ordinal) + "\n", StringComparison.Ordinal))
            problems.Add($"{path}: does not have the exact text about the version check");
        if (!text.Contains($" models.{client.Name} in the profile ", StringComparison.Ordinal))
            problems.Add($"{path}: does not take the model of a role from models.{client.Name}");
    }
    foreach (var id in Strings(foundation, "agents"))
    {
        var path = $"{client.Tree}agents/gm-{id}.md";
        var said = strictUtf8.GetString(output[path]).Split('\n').Count(l => l.StartsWith(ChangesNothing, StringComparison.Ordinal));
        if (unchangingIntents.Contains(Text(JsonNode.Parse(output[$"{client.Tree}foundation/agents/{id}.json"])!, "permissionIntent")))
        {
            if (said != 1)
                problems.Add($"{path}: a role that must change nothing needs one line that starts with: {ChangesNothing}");
        }
        else if (said != 0)
            problems.Add($"{path}: says that the role changes nothing, but its permissionIntent allows a change");
    }
    foreach (var (path, bytes) in output.Where(f => !f.Key.StartsWith(client.Tree + "foundation/catalogue/upstream/", StringComparison.Ordinal)))
    {
        var text = strictUtf8.GetString(bytes);
        var component = path.StartsWith(client.Tree + "skills/", StringComparison.Ordinal) || path.StartsWith(client.Tree + "agents/", StringComparison.Ordinal);
        if (!component && pluginVariable.IsMatch(text))
            problems.Add($"{path}: has the plugin variable, which {client.Harness} replaces only in skills and agents");
        // A capability skill is the same in every harness and gets the path from the entrypoint or the role that uses it, so an entrypoint has to say it.
        if (path.StartsWith(client.Tree + "skills/", StringComparison.Ordinal))
        {
            var entrypoint = entrypoints.Contains(path[client.Tree.Length..]);
            if (!entrypoint && pluginVariable.IsMatch(text))
                problems.Add($"{path}: a capability skill must not name the folder of the plugin; it says <foundation>");
            if (entrypoint && !Regex.IsMatch(text, @"(?m)^`<foundation>` in .* is " + Regex.Escape(client.Foundation) + @"\."))
                problems.Add($"{path}: does not say where <foundation> is");
        }
        if (path != client.Tree + client.Manifest && text.Contains("plugin.json", StringComparison.Ordinal))
            problems.Add($"{path}: names the manifest of the plugin, which is another file in each harness; the version is in foundation/foundation.json");
        foreach (var name in Regex.Matches(text, "(?:<foundation>|" + Regex.Escape(client.Foundation) + @")/([A-Za-z0-9_./-]+\.(?:json|md))\b").Select(m => m.Groups[1].Value).Distinct())
            if (!output.ContainsKey(client.Tree + "foundation/" + name))
                problems.Add($"{path}: names {name}, which is not in the plugin");
        // Leftovers of the copied installation. The bootstrap looks for one, to refuse it.
        if (path != client.Tree + "foundation/BOOTSTRAP.md" && Regex.Match(text, @"\.engineering/manifest\.json|managed files?\b|\.cursor/agents|\.claude/skills/gm-", RegexOptions.IgnoreCase) is { Success: true } left)
            problems.Add($"{path}: speaks of copied files: {left.Value}");
        if (utility.IsMatch(text) || python.IsMatch(text) || text.AsSpan().IndexOfAny('\u2013', '\u2014') >= 0 || text.Contains('\r'))
            problems.Add($"{path}: names the retired utility or Python, or has a dash or carriage return that is not allowed");
    }
}

// What only a file for Grok Build can get wrong. Its rules are the results of the proof with version 2.0.25.
void CheckGrok(SortedDictionary<string, byte[]> output, List<string> problems)
{
    var foundation = JsonNode.Parse(output[grokPlugin.Tree + "foundation/foundation.json"])!;
    foreach (var path in Strings(foundation, "workflows").Select(id => $"{grokPlugin.Tree}skills/gm-{id}/SKILL.md"))
    {
        var text = strictUtf8.GetString(output[path]);
        if (!text.Contains("\n" + GrokStops.Replace(FoundationPlace, grokPlugin.Foundation, StringComparison.Ordinal) + "\n", StringComparison.Ordinal))
            problems.Add($"{path}: does not have the exact text about overrides and specialists");
        if (!text.Contains("\n" + GrokStarts, StringComparison.Ordinal))
            problems.Add($"{path}: does not start a role with the tool Task as the type {PluginName}:gm-<role>");
    }
    // The person starts from this template, because the bootstrap is not available. The check of the sources sees only the one it is made from.
    const string template = "templates/profile.json";
    var package = new Dictionary<string, byte[]>(Below(output, grokPlugin.Tree + "foundation/"));
    var profile = Json(package, template);
    var at = $"{grokPlugin.Tree}foundation/{template}";
    Validate(package, "schemas/profile.schema.json", Json(package, "schemas/profile.schema.json"), profile, at, problems);
    if (profile["providers"] is not JsonArray providers || !providers.Select(p => (string?)p).SequenceEqual([grokPlugin.Name]))
        problems.Add($"{at}: providers must be exactly {grokPlugin.Name}");
    if (profile["models"]?[grokPlugin.Name] is not JsonObject models || !models.Select(m => m.Key).ToHashSet().SetEquals(Strings(foundation, "agents")) || models.Any(m => (string?)m.Value?["model"] != "inherit"))
        problems.Add($"{at}: models.{grokPlugin.Name} must have every role of the plugin on inherit");
    foreach (var id in Strings(foundation, "agents"))
    {
        var path = $"{grokPlugin.Tree}agents/gm-{id}.md";
        var agent = JsonNode.Parse(output[$"{grokPlugin.Tree}foundation/agents/{id}.json"])!;
        var intent = Text(agent, "permissionIntent");
        var lines = strictUtf8.GetString(output[path]).Split('\n');
        var header = lines.Skip(1).TakeWhile(l => l != "---").ToList();
        if (unchangingIntents.Contains(intent) && !header.Contains(GrokReadOnly))
            problems.Add($"{path}: a role that must change nothing needs the line {GrokReadOnly}; nothing else keeps it from writing files in Grok Build");
        // The entrypoints pass no model for inherit, so the file has to say it.
        if (!header.Where(l => l.StartsWith("model:", StringComparison.Ordinal)).SequenceEqual(["model: inherit"]))
            problems.Add($"{path}: needs model: inherit and no other model line");
        if (lines.Any(l => l.Contains("Enforce through native runtime configuration", StringComparison.Ordinal)))
            problems.Add($"{path}: says that the harness enforces the permission intent");
        if (id == "research-specialist" && !lines.Contains(GrokNoWeb))
            problems.Add($"{path}: does not say that it has no web tool");
        foreach (var line in header.Where(l => Regex.IsMatch(l, "^(skills|readonly|disallowedTools|permissionMode):")))
            problems.Add($"{path}: has a line that does nothing in Grok Build: {line}");
        foreach (var skill in Strings(agent, "skills").Where(s => !lines.Contains(ReadSkill(s))))
            problems.Add($"{path}: does not tell the role to read its skill {skill}; Grok Build loads none into a role");
        // Said in the file of the role, because the harness enforces only a part of it or nothing.
        if (unchangingIntents.Contains(intent) && !lines.Any(l => l.StartsWith(ChangesNothing + grokPlugin.Enforced, StringComparison.Ordinal))
            || intent == "test-execution" && !lines.Contains(grokPlugin.TestExecution.TrimEnd('\n')))
            problems.Add($"{path}: does not say what Grok Build does not enforce for this role");
    }
    foreach (var (path, bytes) in output.Where(f => !f.Key.StartsWith(grokPlugin.Tree + "foundation/catalogue/upstream/", StringComparison.Ordinal)))
        if (claudeOnly.Match(strictUtf8.GetString(bytes)) is { Success: true } other)
            problems.Add($"{path}: is only right in Claude Code: {other.Value}");
}

SortedDictionary<string, byte[]> Below(SortedDictionary<string, byte[]> files, string tree) =>
    new(files.Where(f => f.Key.StartsWith(tree, StringComparison.Ordinal)).ToDictionary(f => f.Key[tree.Length..], f => f.Value), StringComparer.Ordinal);

void ComparePlugins(Dictionary<string, byte[]> source, SortedDictionary<string, byte[]> plugins, List<string> problems)
{
    foreach (var (path, bytes) in plugins)
        if (!source.TryGetValue(path, out var committed) || !committed.AsSpan().SequenceEqual(bytes))
            problems.Add($"{path} is missing or differs from what the sources render; run with --write");
    foreach (var path in source.Keys.Where(k => (k.StartsWith("plugins/", StringComparison.Ordinal) || pluginPackages.Values.Any(p => k.StartsWith(IndexTree(p.Index), StringComparison.Ordinal))) && !plugins.ContainsKey(k)))
        problems.Add($"{path} is not rendered by the sources; run with --write");
}

void CompareDist(Dictionary<string, byte[]> source, SortedDictionary<string, byte[]> rendered, List<string> problems)
{
    foreach (var (path, bytes) in rendered)
        if (!source.TryGetValue("dist/" + path, out var committed))
            problems.Add($"dist/{path} is missing; run with --write");
        else if (!committed.AsSpan().SequenceEqual(bytes))
            problems.Add($"dist/{path} differs from what the sources render; run with --write");
    foreach (var path in source.Keys.Where(k => k.StartsWith("dist/", StringComparison.Ordinal) && !rendered.ContainsKey(k[5..])))
        problems.Add($"{path} is not rendered by the sources; run with --write");
}

// ---- The shell helpers of the procedures, run with bash and Git on a copy of dist in the temporary directory. No repository and no commit is needed. ----

void ShellCheck(Dictionary<string, byte[]> source, SortedDictionary<string, byte[]> rendered, List<string> problems, string? only = null)
{
    var bash = Bash();
    if (bash is null)
    {
        problems.Add("bash is missing: the shell helpers of the procedures cannot be checked. On Windows it comes with Git for Windows");
        return;
    }
    // The block is the same in every procedure; Check compares them.
    var helpers = Regex.Match(Utf8(source, "UPDATE.md"), "# manifest helpers:.*?# end of manifest helpers\n", RegexOptions.Singleline).Value;
    var agents = rendered.Keys.Where(k => agentFile.IsMatch(k)).ToList();
    var claude = agents.Where(a => a.StartsWith(".claude/", StringComparison.Ordinal)).ToList();
    var cursor = agents.Except(claude).ToList();
    var last = $"verified: {rendered.Count - 1} entries of manifest.json";

    List<string> Expect(string name, string folder, IEnumerable<(string Path, Func<string, string> Edit)> edits, IEnumerable<string> expected, string keep = "")
    {
        var problems = new List<string>();
        var temp = Directory.CreateTempSubdirectory("foundation-shell-").FullName;
        try
        {
            foreach (var (path, bytes) in rendered)
            {
                Directory.CreateDirectory(Path.GetDirectoryName(Path.Combine(temp, path))!);
                File.WriteAllBytes(Path.Combine(temp, path), bytes);
            }
            foreach (var (path, edit) in edits)
                File.WriteAllText(Path.Combine(temp, path), edit(rendered.TryGetValue(path, out var delivered) ? strictUtf8.GetString(delivered) : ""), strictUtf8);
            File.WriteAllText(Path.Combine(temp, "check.sh"), $"KEEP=\"{keep}\"\n{helpers}verify manifest.json {folder}\n");
            var start = new ProcessStartInfo(bash, ["--noprofile", "--norc", "check.sh"]) { WorkingDirectory = temp, RedirectStandardOutput = true, RedirectStandardError = true, UseShellExecute = false };
            using var run = Process.Start(start)!;
            var errors = run.StandardError.ReadToEndAsync();
            var said = run.StandardOutput.ReadToEnd().Split('\n', StringSplitOptions.RemoveEmptyEntries).Select(l => l.TrimEnd('\r')).Concat(errors.Result.Split('\n', StringSplitOptions.RemoveEmptyEntries).Select(l => "error: " + l)).ToHashSet();
            run.WaitForExit();
            var wanted = expected.ToHashSet();
            foreach (var line in wanted.Except(said))
                problems.Add($"shell helpers, {name}: did not print: {line}");
            foreach (var line in said.Except(wanted))
                problems.Add($"shell helpers, {name}: printed: {line}");
            if ((run.ExitCode == 0) != wanted.Contains(last))
                problems.Add($"shell helpers, {name}: ended with {run.ExitCode}");
        }
        finally { Directory.Delete(temp, recursive: true); }
        return problems;
    }
    static string Insert(string text, int line, string added) { var lines = text.Split('\n').ToList(); lines.Insert(line - 1, added); return string.Join("\n", lines); }
    static string Set(string text, int line, string value) { var lines = text.Split('\n'); lines[line - 1] = value; return string.Join("\n", lines); }

    // A model on line 4 is accepted in a workspace and reported; nothing else changed.
    var pinned = agents.ToDictionary(a => a, a => (Func<string, string>)(t => a.StartsWith(".claude/", StringComparison.Ordinal) ? Set(t, 4, "model: fable") : Insert(t, 4, "model: some-model-5-2-high")));
    const string special = ".claude/agents/gm-some-specialist.md";
    string[] chosen = [claude[0], claude[^1], cursor[0], cursor[^1]];
    // One agent file for each kind of change, so that one run shows all of them. Each has a valid model, unless the model line is what is wrong.
    (string Path, Func<string, string> Edit)[] broken =
    [
        (claude[0], t => pinned[claude[0]](t).Replace("\nPermission intent", "\nOther intent", StringComparison.Ordinal)), (cursor[0], t => pinned[cursor[0]](t).Replace("\nPermission intent", "\nOther intent", StringComparison.Ordinal)),
        (claude[1], t => pinned[claude[1]](t) + "model: opus\n"), (cursor[1], t => Insert(pinned[cursor[1]](t), 5, "model: other")),
        (claude[2], t => Set(t, 4, "model: \"opus\"")), (cursor[2], t => Insert(t, 4, "model: \"some-model\"")),
        (claude[3], t => Set(t, 4, "model: opus[effort=high]")), (cursor[3], t => Insert(t, 4, "model: some-model[effort=high]")),
        (claude[4], t => Insert(Set(t, 4, "x: y"), 5, "model: opus")), (cursor[4], t => Insert(t, 3, "model: some-model")),
        (claude[5], t => pinned[claude[5]](t).Replace("\n", "\r\n", StringComparison.Ordinal)), (cursor[5], t => pinned[cursor[5]](t).Replace("\n", "\r\n", StringComparison.Ordinal)),
        (claude[6], t => pinned[claude[6]](t)[..^1]), (cursor[6], t => pinned[cursor[6]](t)[..^1]),
        (claude[7], t => Set(t, 4, "model: Opus")), (cursor[7], t => Insert(t, 4, "model: Some-Model")),
        (".engineering/constitution.md", t => t + "x\n"),
    ];
    (string Name, Func<string, List<string>> Run)[] runs =
    [
        ("a clean tree", n => Expect(n, ".", [], [last])),
        ("a chosen model", n => Expect(n, ".", chosen.Select(a => (a, pinned[a])), chosen.Select(a => $"model: {a} {(a.StartsWith(".claude/", StringComparison.Ordinal) ? "fable" : "some-model-5-2-high")}").Append(last))),
        // An override and a specialist are not compared, but their model is printed, so that all can be compared with the profile.
        ("the workspace's own agents", n => Expect(n, ".",
            [(claude[0], t => pinned[claude[0]](t) + "x\n"), (cursor[0], t => t + "x\n"), (special, _ => "---\nname: gm-some-specialist\ndescription: \"x\"\nmodel: opus\n---\n")],
            [$"kept: {claude[0]}", $"kept: {cursor[0]}", $"model: {claude[0]} fable", $"model: {cursor[0]} none in line 4", $"model: {special} opus", last], $"{claude[0]} {cursor[0]}")),
        ("changed files", n => Expect(n, ".", broken, broken.Select(b => $"differs: {b.Path}"))),
        // The foundation's own tree is compared as it is: a model there is a change.
        ("a model in the foundation", n => Expect(n, "./", [(claude[0], pinned[claude[0]])], [$"differs: {claude[0]}"])),
    ];
    // Each has a folder of its own, so they run at the same time.
    problems.AddRange(runs.Where(r => only is null || r.Name == only).AsParallel().AsOrdered().SelectMany(r => r.Run(r.Name)));
}

// On Windows the bash on the path can be the one of WSL, which has another Git and other paths: take the one next to Git.
string? Bash()
{
    if (!OperatingSystem.IsWindows())
        return (Environment.GetEnvironmentVariable("PATH") ?? "").Split(Path.PathSeparator).Where(f => f.Length > 0).Select(f => Path.Combine(f, "bash")).FirstOrDefault(File.Exists);
    using var git = Process.Start(new ProcessStartInfo("git", ["--exec-path"]) { RedirectStandardOutput = true, UseShellExecute = false })!;
    var folder = new DirectoryInfo(git.StandardOutput.ReadToEnd().Trim());
    git.WaitForExit();
    for (var at = folder; at is not null; at = at.Parent)
        if (File.Exists(Path.Combine(at.FullName, "bin", "bash.exe")) && File.Exists(Path.Combine(at.FullName, "cmd", "git.exe")))
            return Path.Combine(at.FullName, "bin", "bash.exe");
    return null;
}

// ---- Negative cases ----

int Negative(Dictionary<string, byte[]> source)
{
    var baseline = new List<string>();
    var dist = CheckAndRender(source, baseline);
    var packages = CheckAndRenderPlugins(source, baseline);
    CompareDist(source, dist, baseline);
    ComparePlugins(source, packages, baseline);
    if (baseline.Count > 0)
        throw new InvalidDataException("the unchanged tree already fails: " + baseline[0]);

    var failed = 0;
    var cases = JsonNode.Parse(File.ReadAllBytes(Path.Combine(root, "scripts", "negative-cases.json")))!.AsArray();
    foreach (var item in cases.Select(c => c!))
    {
        var name = Text(item, "name");
        var file = Text(item, "file");
        var changed = new Dictionary<string, byte[]>(source);
        Action<SortedDictionary<string, byte[]>>? tamper = null;
        Action<SortedDictionary<string, byte[]>>? tamperPlugin = null;
        switch (Text(item, "change"))
        {
            case "add":
                changed[file] = item["base64"] is null ? Encoding.UTF8.GetBytes(Text(item, "text")) : Convert.FromBase64String(Text(item, "base64"));
                break;
            case "remove":
                if (!changed.Remove(file))
                    throw new InvalidDataException($"{name}: {file} does not exist");
                break;
            case "replace":
                var text = Utf8(source, file);
                var old = Text(item, "old");
                var at = text.IndexOf(old, StringComparison.Ordinal);
                if (at < 0)
                    throw new InvalidDataException($"{name}: {file} no longer contains the text to replace");
                changed[file] = Encoding.UTF8.GetBytes(string.Concat(text.AsSpan(0, at), Text(item, "text"), text.AsSpan(at + old.Length)));
                break;
            case "replace-rendered":
                // For a rule about the renderer itself, which no change to a source can break.
                Action<SortedDictionary<string, byte[]>> edit = output =>
                {
                    var before = strictUtf8.GetString(output[file]);
                    var after = before.Replace(Text(item, "old"), Text(item, "text"), StringComparison.Ordinal);
                    output[file] = after != before ? Encoding.UTF8.GetBytes(after) : throw new InvalidDataException($"{name}: {file} no longer contains the text to replace");
                };
                if (IsInDist(name, file, dist.Keys, packages.Keys))
                    tamper = edit;
                else
                    tamperPlugin = output => { if (output.ContainsKey(file)) edit(output); };
                break;
            default:
                throw new InvalidDataException($"{name}: unknown change");
        }
        var problems = new List<string>();
        var rendered = CheckAndRender(changed, problems, tamper);
        var plugins = CheckAndRenderPlugins(changed, problems, tamperPlugin);
        if (problems.Count == 0)
        {
            CompareDist(changed, rendered, problems);
            ComparePlugins(changed, plugins, problems);
        }
        var expected = Text(item, "expect");
        var hit = problems.FirstOrDefault(p => p.Contains(expected, StringComparison.Ordinal));
        failed += hit is null ? 1 : 0;
        Console.WriteLine(hit is not null ? $"fails as it should: {name}: {hit}"
            : $"NOT DETECTED: {name}: expected \"{expected}\", got {(problems.Count == 0 ? "no problem" : string.Join("; ", problems))}");
    }
    // Each mistake is made in the helper block of a copy and has to be seen by running it. The runs do not depend on each other.
    (string Name, string Run, string Old, string New)[] helperMistakes =
    [
        ("the helpers accept any text as a model", "changed files", "s/^model: [a-z0-9][a-z0-9.-]*$/model: inherit/", "s/^model: .*$/model: inherit/"),
        ("the helpers accept a model on any line", "changed files", "'4{/^model: [a-z0-9][a-z0-9.-]*$/d;}'", "'/^model: [a-z0-9][a-z0-9.-]*$/d'"),
        ("the helpers do not know a chosen model", "a chosen model", "s/^model: [a-z0-9][a-z0-9.-]*$/model: inherit/", "s/^model: x$/model: inherit/"),
        // Only there does sed drop carriage returns, so only there is the look for them needed.
        .. OperatingSystem.IsWindows() ? [("the helpers do not look for carriage returns", "changed files", "-eq 0 ] && [ -z \"$(tail", "-ge 0 ] && [ -z \"$(tail")] : ((string, string, string, string)[])[],
        ("the helpers do not print the model of an override", "the workspace's own agents", "{ kept \"$p\" || ! grep", "{ ! grep"),
        ("the helpers do not print the model of a specialist", "the workspace's own agents", "{ kept \"$p\" || ! grep", "{ kept \"$p\" || grep"),
        ("the helpers never see a difference", "changed files", "else echo \"differs: $p\"", "else echo same"),
    ];
    var shell = helperMistakes.AsParallel().AsOrdered().Select(m =>
    {
        var text = Utf8(source, "UPDATE.md");
        if (!text.Contains(m.Old, StringComparison.Ordinal))
            throw new InvalidDataException($"{m.Name}: UPDATE.md no longer contains the text to replace");
        var found = new List<string>();
        ShellCheck(new Dictionary<string, byte[]>(source) { ["UPDATE.md"] = Encoding.UTF8.GetBytes(text.Replace(m.Old, m.New, StringComparison.Ordinal)) }, CheckAndRender(source, []), found, m.Run);
        return (m.Name, Detected: found.Any(p => p.StartsWith("shell helpers", StringComparison.Ordinal)));
    }).ToList();
    var disk = PackageCases().Concat(DiskCases()).Concat(shell).ToList();
    foreach (var (name, detected) in disk)
    {
        failed += detected ? 0 : 1;
        Console.WriteLine($"{(detected ? "fails as it should" : "NOT DETECTED")}: {name}");
    }
    Console.WriteLine($"{cases.Count + disk.Count - failed} of {cases.Count + disk.Count} negative cases detected.");
    return failed == 0 ? 0 : 1;
}

// Where the file of a replace-rendered case is: in dist/, or by its path in the repository in a package.
static bool IsInDist(string name, string file, ICollection<string> dist, ICollection<string> packages) =>
    dist.Contains(file) || (packages.Contains(file) ? false : throw new InvalidDataException($"{name}: nothing renders {file}"));

static bool Refused(Action action, string expected)
{
    try { action(); }
    catch (InvalidDataException ex) { return ex.Message.Contains(expected, StringComparison.Ordinal); }
    return false;
}

// The map of packages is code, which no change to a source can break, so its rules get a wrong map here.
List<(string Name, bool Detected)> PackageCases()
{
    var twice = new List<string>();
    Together([("one", new() { ["plugins/x.md"] = [1] }), ("two", new() { ["plugins/x.md"] = [1] })], twice);
    return
    [
        ("an index is at the repository root", Refused(() => CheckPackages([("one", "marketplace.json")]), "the index marketplace.json of the client one must be in a folder without other files")),
        ("an index is in a folder with sources", Refused(() => CheckPackages([("one", "docs/marketplace.json")]), "the index docs/marketplace.json of the client one must be in a folder without other files")),
        ("an index is in a folder that is not loaded", Refused(() => CheckPackages([("one", ".github/marketplace.json")]), "the index .github/marketplace.json of the client one must be in a folder without other files")),
        .. ((string[])["../x/marketplace.json", ".x/../docs/marketplace.json", "./docs/marketplace.json", "/x/marketplace.json", "C:/x/marketplace.json", @".x\marketplace.json"])
            .Select(index => ($"an index has the path {index}", Refused(() => CheckPackages([("one", index)]), $"the index {index} of the client one is not a path inside the repository"))),
        ("two clients have the same index", Refused(() => CheckPackages([("one", ".x/marketplace.json"), ("two", ".x/marketplace.json")]), "the clients one and two have the same index .x/marketplace.json")),
        ("a negative case changes a file that nothing renders", Refused(() => IsInDist("x", "plugins/x.md", ["a"], ["plugins/y.md"]), "x: nothing renders plugins/x.md")),
        ("two clients render the same path", twice is ["plugins/x.md: rendered by the clients one and two"]),
    ];
}

// What only a real folder can show. The folder is new and in the temporary directory.
List<(string Name, bool Detected)> DiskCases()
{
    var temp = Directory.CreateTempSubdirectory("foundation-negative-").FullName;
    var link = Path.Combine(temp, "tree", "link");
    try
    {
        var outside = Path.Combine(temp, "outside.txt");
        var escaped = Refused(() => Write(temp, [], new SortedDictionary<string, byte[]> { ["../outside.txt"] = [1] }), "leads outside dist/") && !File.Exists(outside);
        File.WriteAllText(outside, "x");
        var deleted = Refused(() => Write(temp, new Dictionary<string, byte[]> { ["dist/../outside.txt"] = [1] }, []), "leads outside dist/") && File.Exists(outside);
        // Two rendered files, one of them changed, a stale file beside each, and a source that --write has to leave alone.
        var repository = Path.Combine(temp, "repository");
        var index = pluginPackages["claude"].Index;
        var stale = new[] { "plugins/other/x.md", IndexTree(index) + "x.md" };
        foreach (var path in stale.Concat(["plugins/claude/x.md", "docs/x.md"]))
        {
            Directory.CreateDirectory(Path.GetDirectoryName(Path.Combine(repository, path))!);
            File.WriteAllBytes(Path.Combine(repository, path), [1]);
        }
        // Read and compared as a run does it, so that a file the run never sees is not one of the case.
        var before = LoadFiles(repository);
        SortedDictionary<string, byte[]> after = new() { ["plugins/claude/x.md"] = [2], [index] = [2] };
        var seen = new List<string>();
        ComparePlugins(before, after, seen);
        WritePlugins(repository, before, after);
        bool Holds(string path, byte value) => File.Exists(Path.Combine(repository, path)) && File.ReadAllBytes(Path.Combine(repository, path)) is [var only] && only == value;
        var reported = stale.All(f => seen.Contains($"{f} is not rendered by the sources; run with --write"));
        var cleaned = !stale.Any(f => File.Exists(Path.Combine(repository, f))) && Holds("plugins/claude/x.md", 2) && Holds(index, 2) && Holds("docs/x.md", 1);
        Directory.CreateDirectory(Path.Combine(temp, "tree"));
        Directory.CreateDirectory(Path.Combine(temp, "target"));
        // A junction needs no privilege on Windows; a symbolic link does.
        if (OperatingSystem.IsWindows())
        {
            using var made = Process.Start(new ProcessStartInfo("cmd", ["/c", "mklink", "/J", link, Path.Combine(temp, "target")]) { RedirectStandardOutput = true, UseShellExecute = false })!;
            made.WaitForExit();
        }
        else
            Directory.CreateSymbolicLink(link, Path.Combine(temp, "target"));
        return [("a file would be written outside dist", escaped), ("a file would be deleted outside dist", deleted), ("a stale file outside the packages is not reported", reported), ("a stale file outside the packages would stay after --write", cleaned), ("a folder is a link", Refused(() => Files(new DirectoryInfo(Path.Combine(temp, "tree"))).Count(), "is a link"))];
    }
    finally
    {
        if (Directory.Exists(link))
            Directory.Delete(link);
        Directory.Delete(temp, recursive: true);
    }
}

// ---- JSON Schema. CheckSchema walks a whole schema without an instance, so a mistake under an empty list is found too. ----

void CheckSchema(Dictionary<string, byte[]> source, string file, JsonNode? schema, string at, List<string> problems)
{
    void Require(bool condition, string message)
    {
        if (!condition)
            problems.Add($"{at}: {message}");
    }
    bool IsStrings(JsonNode? node) => node is JsonArray { Count: > 0 } list && list.All(i => TypeOf(i) == "string");

    if (schema is not JsonObject members)
    {
        problems.Add($"{at}: a schema must be an object");
        return;
    }
    foreach (var (keyword, rule) in members)
        switch (keyword)
        {
            case "$schema" or "title" or "$comment":
                Require(TypeOf(rule) == "string", $"{keyword} must be a string");
                break;
            case "$ref":
                var target = TypeOf(rule) == "string" ? (string)rule! : "";
                Require(target.StartsWith("#/$defs/", StringComparison.Ordinal) ? Json(source, file)["$defs"]?[target[8..]] is not null
                    : source.ContainsKey("schemas/" + target) && !referenceOnly.Contains("schemas/" + target), $"$ref leads nowhere: {target}");
                break;
            case "type":
                var names = rule is JsonArray ? rule : new JsonArray(rule?.DeepClone());
                Require(IsStrings(names) && names!.AsArray().All(n => (string)n! is "null" or "object" or "array" or "string" or "number" or "boolean"), "type names an unknown type");
                break;
            case "const":
                break;
            case "enum":
                Require(rule is JsonArray { Count: > 0 }, "enum must be a list with values");
                break;
            case "pattern":
                try { _ = new Regex(TypeOf(rule) == "string" ? (string)rule! : "("); }
                catch (ArgumentException) { problems.Add($"{at}: pattern is not a regular expression"); }
                break;
            case "minLength" or "minItems":
                Require(rule is JsonValue number && number.TryGetValue<int>(out var least) && least >= 0, $"{keyword} must be a number, not negative");
                break;
            case "uniqueItems":
                Require(TypeOf(rule) == "boolean", "uniqueItems must be true or false");
                break;
            case "required":
                Require(IsStrings(rule) && rule!.AsArray().All(n => (members["properties"] as JsonObject)?.ContainsKey((string)n!) == true), "required names a member that properties does not have");
                break;
            case "items":
                CheckSchema(source, file, rule, $"{at}/items", problems);
                break;
            case "additionalProperties":
                if (TypeOf(rule) != "boolean")
                    CheckSchema(source, file, rule, $"{at}/additionalProperties", problems);
                break;
            case "properties" or "$defs":
                Require(rule is JsonObject, $"{keyword} must be an object");
                foreach (var (name, member) in rule as JsonObject ?? [])
                    CheckSchema(source, file, member, $"{at}/{keyword}/{name}", problems);
                break;
            default:
                problems.Add($"{at}: this script does not check the keyword {keyword}");
                break;
        }
}

// ---- Validation of a value, with the keywords these schemas use. An unknown keyword is an error, so nothing is skipped silently. ----

void Validate(Dictionary<string, byte[]> source, string file, JsonNode schema, JsonNode? value, string at, List<string> problems)
{
    void Fail(string message) => problems.Add($"{at}: {message} ({file})");
    foreach (var (keyword, rule) in schema.AsObject())
    {
        var obj = value as JsonObject;
        var array = value as JsonArray;
        var text = value?.GetValueKind() == JsonValueKind.String ? (string?)value : null;
        switch (keyword)
        {
            case "$schema" or "title" or "$comment" or "$defs":
                break;
            case "$ref":
                var target = (string)rule!;
                if (target.StartsWith("#/$defs/", StringComparison.Ordinal))
                    Validate(source, file, Member(Member(Json(source, file), "$defs"), target[8..]), value, at, problems);
                else
                    Validate(source, "schemas/" + target, Json(source, "schemas/" + target), value, at, problems);
                break;
            case "type":
                var types = rule is JsonArray many ? many.Select(t => (string)t!) : [(string)rule!];
                if (!types.Contains(TypeOf(value)))
                    Fail($"is {TypeOf(value)}, not {string.Join(" or ", types)}");
                break;
            case "const":
                if (!JsonNode.DeepEquals(rule, value))
                    Fail($"is not {rule!.ToJsonString()}");
                break;
            case "enum":
                if (!rule!.AsArray().Any(e => JsonNode.DeepEquals(e, value)))
                    Fail("is not one of the allowed values");
                break;
            case "pattern":
                if (text is not null && !Regex.IsMatch(text, (string)rule!))
                    Fail($"does not match {rule}");
                break;
            case "minLength":
                if (text is not null && text.Length < (int)rule!)
                    Fail("is too short");
                break;
            case "minItems":
                if (array is not null && array.Count < (int)rule!)
                    Fail("has too few items");
                break;
            case "uniqueItems":
                if (array is not null && (bool)rule! && array.Select(i => i?.ToJsonString()).Distinct().Count() != array.Count)
                    Fail("has an item twice");
                break;
            case "items":
                for (var i = 0; array is not null && i < array.Count; i++)
                    Validate(source, file, rule!, array[i], $"{at}[{i}]", problems);
                break;
            case "required":
                foreach (var name in rule!.AsArray().Select(n => (string)n!).Where(n => obj is not null && !obj.ContainsKey(n)))
                    Fail($"has no {name}");
                break;
            case "properties":
                foreach (var (name, member) in rule!.AsObject())
                    if (obj is not null && obj.TryGetPropertyValue(name, out var present))
                        Validate(source, file, member!, present, $"{at}.{name}", problems);
                break;
            case "additionalProperties":
                var declared = schema["properties"] as JsonObject;
                foreach (var (name, extra) in obj?.Where(p => declared?.ContainsKey(p.Key) != true) ?? [])
                    if (rule is JsonObject member)
                        Validate(source, file, member, extra, $"{at}.{name}", problems);
                    else if (!(bool)rule!)
                        Fail($"has an unknown member {name}");
                break;
            default:
                throw new InvalidDataException($"{file}: this script does not check the keyword {keyword}");
        }
    }
}

string TypeOf(JsonNode? value) => value?.GetValueKind() switch
{
    null or JsonValueKind.Null => "null",
    JsonValueKind.Object => "object",
    JsonValueKind.Array => "array",
    JsonValueKind.String => "string",
    JsonValueKind.Number => "number",
    _ => "boolean",
};

// ---- Files and Git ----

string FindRoot()
{
    for (var folder = new DirectoryInfo(Environment.CurrentDirectory); folder is not null; folder = folder.Parent)
        if (File.Exists(Path.Combine(folder.FullName, "foundation.json")) && File.Exists(Path.Combine(folder.FullName, "scripts", "build.cs")))
            return folder.FullName;
    throw new InvalidDataException("Run this inside the foundation repository.");
}

Dictionary<string, byte[]> Load(string folder)
{
    var source = LoadFiles(folder);
    source[GitIndex] = Encoding.UTF8.GetBytes(Index(folder));
    return source;
}

Dictionary<string, byte[]> LoadFiles(string folder)
{
    // Two indexes can share a folder or be one below the other.
    var files = rootFiles.Select(f => Path.Combine(folder, f)).Where(File.Exists)
        .Concat(folders.Concat(pluginPackages.Values.Select(p => IndexTree(p.Index).TrimEnd('/'))).Select(f => Path.Combine(folder, f)).Where(Directory.Exists).SelectMany(f => Files(new DirectoryInfo(f)))).Distinct();
    return files.ToDictionary(f => Path.GetRelativePath(folder, f).Replace('\\', '/'), File.ReadAllBytes, StringComparer.Ordinal);
}

// Refuses a symbolic link or junction instead of following it, so nothing outside the repository is read, written or deleted.
IEnumerable<string> Files(DirectoryInfo folder)
{
    if (folder.LinkTarget is not null)
        throw new InvalidDataException($"{folder.FullName} is a link");
    foreach (var entry in folder.EnumerateFileSystemInfos())
        if (entry.LinkTarget is not null)
            throw new InvalidDataException($"{entry.FullName} is a link");
        else if (entry is DirectoryInfo child)
            foreach (var file in Files(child))
                yield return file;
        else
            yield return entry.FullName;
}

void Write(string folder, Dictionary<string, byte[]> source, SortedDictionary<string, byte[]> rendered, string tree = "dist/")
{
    var dist = Path.GetFullPath(Path.Combine(folder, tree.TrimEnd('/'))) + Path.DirectorySeparatorChar;
    string Inside(string path)
    {
        var full = Path.GetFullPath(Path.Combine(dist, path));
        return full.StartsWith(dist, StringComparison.Ordinal) ? full : throw new InvalidDataException($"{path} leads outside {tree}");
    }
    foreach (var stale in source.Keys.Where(k => k.StartsWith(tree, StringComparison.Ordinal) && !rendered.ContainsKey(k[tree.Length..])))
        File.Delete(Inside(stale[tree.Length..]));
    foreach (var (path, bytes) in rendered)
    {
        var target = Inside(path);
        Directory.CreateDirectory(Path.GetDirectoryName(target)!);
        File.WriteAllBytes(target, bytes);
    }
}

// All of plugins/ and the folder of each index, also of a client that is no longer rendered.
void WritePlugins(string folder, Dictionary<string, byte[]> source, SortedDictionary<string, byte[]> plugins)
{
    foreach (var tree in pluginPackages.Values.Select(p => IndexTree(p.Index)).Prepend("plugins/"))
        Write(folder, source, Below(plugins, tree), tree);
}

string Index(string folder)
{
    using var git = Process.Start(new ProcessStartInfo("git", ["-C", folder, "ls-files", "--stage"]) { RedirectStandardOutput = true, UseShellExecute = false })!;
    var index = git.StandardOutput.ReadToEnd();
    git.WaitForExit();
    return git.ExitCode == 0 ? index : throw new InvalidDataException("git ls-files failed");
}

string BlobHash(byte[] bytes) => Convert.ToHexStringLower(SHA1.HashData([.. Encoding.ASCII.GetBytes($"blob {bytes.Length}\0"), .. bytes]));

byte[] Bytes(Dictionary<string, byte[]> source, string path) => source.TryGetValue(path, out var bytes) ? bytes : throw new InvalidDataException($"{path} is missing");
string Utf8(Dictionary<string, byte[]> source, string path)
{
    try { return strictUtf8.GetString(Bytes(source, path)); }
    catch (DecoderFallbackException) { throw new InvalidDataException($"{path} is not valid UTF-8"); }
}
JsonNode Json(Dictionary<string, byte[]> source, string path)
{
    try { return JsonNode.Parse(Utf8(source, path)) ?? throw new InvalidDataException($"{path} is null"); }
    catch (JsonException ex) { throw new InvalidDataException($"{path}: {ex.Message}"); }
}
JsonNode Member(JsonNode node, string name) => node[name] ?? throw new InvalidDataException($"{name} is missing at {node.GetPath()}");
string Text(JsonNode node, string name) => (string)Member(node, name)!;
List<string> Strings(JsonNode node, string name) => [.. Member(node, name).AsArray().Select(n => (string)n!)];
string Quote(string text) => "\"" + JsonEncodedText.Encode(text, JavaScriptEncoder.UnsafeRelaxedJsonEscaping) + "\"";
HashSet<string> Names(Dictionary<string, byte[]> source, string prefix, string suffix) =>
    [.. source.Keys.Where(k => k.StartsWith(prefix, StringComparison.Ordinal) && k.EndsWith(suffix, StringComparison.Ordinal)).Select(k => k[prefix.Length..^suffix.Length])];

// What is different between the packages, apart from the header of a role file, which Agent knows. Changes and Bootstrap are files in providers/plugin/.
// Without: delivered files this package leaves out. WorkspaceRoles: how the check around a role that must change nothing counts an override and a specialist. Enforced: what the harness keeps a role that must change nothing from, for its file. TestExecution: the same for the role that runs tests.
record PluginClient(string Name, string Harness, string Tree, string Index, string Manifest, string Root, string? Changes, string Bootstrap, string[] Without, string WorkspaceRoles, string Enforced, string TestExecution)
{
    public string Foundation => Root + "/foundation";
}
