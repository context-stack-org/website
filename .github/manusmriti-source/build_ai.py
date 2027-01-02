"""Builds the files for AI readers from the one source of the standard. Nothing here is written by hand except START_FOR_AI.src.md.
Usage: python build_ai.py manusmriti_0.9f.md output_folder"""
import hashlib, json, os, re, shutil, sys
import yaml  # pip install pyyaml
src, out = sys.argv[1:3]
text = open(src, encoding="utf-8").read()
version = hashlib.sha256(text.encode()).hexdigest()[:12]
main = text[:text.index("## Annex A")]
clean = lambda s: re.sub(r"\s+", " ", re.sub(r"\\([.|_*\[\]#~<>-])", r"\1", re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s))).replace("**", "").strip()
def table(block):
    rows = [re.split(r"(?<!\\)\|", l.strip())[1:-1] for l in block if l.strip().startswith("|")]
    return [[clean(c) for c in r] for r in rows if not all(re.fullmatch(r"[\s:-]*", c) for c in r)]
def sentences(s):
    return [x.strip() for x in re.split(r"(?<=[.!?])\s+(?=[A-Z“])", s) if x.strip()]
def rules_of(s):
    """A sentence that starts with a pronoun belongs to the rule before it, so that each rule can be read alone."""
    out = []
    for x in sentences(s):
        if out and re.match(r"(It|They|If they|If it|If this|This|These|Both|Exception:?|Exception for) ", x) and not x.startswith("This process"): out[-1] += " " + x
        else: out.append(x)
    return out
def section(title, level):
    m = re.search(rf"(?m)^{'#'*level} {re.escape(title)}\s*$", main)
    if not m: sys.exit(f"STOP: section missing: {title}")
    rest = main[m.end():]; e = re.search(rf"(?m)^#{{1,{level}}} ", rest)
    return rest[:e.start()] if e else rest
def numbered(block): return [clean(x) for x in re.findall(r"(?m)^\d+\.\s+(.+)$", block)]
phases = {}
domains = dict(re.findall(r"(?m)^## Domain (\d): (.+)$", main))
need = ["Purpose","Phase","Roles","Input","Steps","Rule","Output","Evidence","Enforced by"]
processes = []
for m in re.finditer(r"(?m)^### ([1-7]\.\d) (.+)$", main):
    rest = main[m.end():]; e = re.search(r"(?m)^#{2,3} ", rest); body = rest[:e.start()] if e else rest
    t = {r[0]: r[1] for r in table(body.split("\n")) if len(r) == 2 and r[0] in need}
    missing = [n for n in need if n not in t]
    if missing: sys.exit(f"STOP: {m[1]} has no line {missing}")
    after = body[body.index("Enforced by"):].split("\n", 1)[1]
    after = re.sub(r"(?m)^(\|.*)\|$", r"\1|", after).strip()
    before = body[:body.index("| Purpose")]
    before = re.sub(r"(?m)^\|.*$", "", before).strip()
    processes.append({"id": m[1], "name": m[2].strip(), "domain": domains[m[1][0]], "phase": t["Phase"], "purpose": t["Purpose"],
        "roles": t["Roles"], "input": t["Input"], "steps": sentences(t["Steps"]),
        "rules": [{"id": f"{m[1]}-R{i}", "text": s} for i, s in enumerate(rules_of(t["Rule"]), 1)],
        "output": t["Output"], "evidence": t["Evidence"], "enforced_by": t["Enforced by"],
        "more": "\n\n".join(x for x in (before, after) if x)})
blocks = [dict(zip(("question","block","process"), r)) for r in table(section("Blocks", 3).split("\n"))[1:]]
opt = {p for b in blocks for p in re.findall(r"\d\.\d", b["process"])}
for p in processes:
    p["applies"] = "when a person is meant to step back" if p["id"] == "2.2" else \
        "only with a block: " + "; ".join(b["question"] for b in blocks if p["id"] in b["process"]) if p["id"] in opt else "always"
data = {"name": "Manusmriti Standard", "draft": "0.9", "source_hash": version,
  "note": "Generated. Rule numbers can still change until version 1.0.",
  "follows_when": "four conditions are met, see 'compliance'",
  "how_to_read": clean(re.search(r"\*\*How to read it\.\*\*.*", main)[0]),
  "compliance": clean(re.search(r"\*\*Compliance\.\*\*.*", main)[0]),
  "for_ai_assistants": numbered(section("Rules for AI assistants", 3)),
  "principles": [{"id": f"P{i}", "text": s} for i, s in enumerate(numbered(section("Principles", 2)), 1)],
  "role_rules": [{"id": f"ROLE-R{i}", "text": s} for i, s in enumerate(numbered(section("Rules for the roles", 3)), 1)],
  "agent_states": [dict(zip(("state","meaning","may_touch","who","ends"), r)) for r in table(section("Agent lifecycle", 3).split("#### ")[0].split("\n"))[1:]],
  "agent_life_rules": [{"id": f"LIFE-R{i}", "text": s} for i, s in enumerate(numbered(section("Agent lifecycle", 3).split("#### ")[0]), 1)],
  "damage_levels": [dict(zip(("damage","correct_in_a_row","confirmation","facts","audit"), r)) for r in table(section("Damage level", 4).split("\n"))[1:]],
  "base_plate": [dict(zip(("part","question","process"), r)) for r in table(section("Base plate", 3).split("\n"))[1:]],
  "blocks": blocks,
  "goal_rules": [{"id": f"GOAL-R{i}", "text": s} for i, s in enumerate(numbered(section("Guardrails for goals", 4)), 1)],
  "where_an_agent_runs": section("Runtime location", 4).strip(),
  "nothing_runs_forever": section("Expiry dates", 4).strip(),
  "architect_rules": [{"id": f"ARCH-R{i}", "text": s} for i, s in enumerate(numbered(section("Solution architect approval (mandatory)", 3)), 1)],
  "processes": processes}
if len(processes) != int(re.search(r"The (\d+) processes", main)[1]): sys.exit("STOP: number of processes differs from the heading")
os.makedirs(out, exist_ok=True)
json.dump(data, open(os.path.join(out, "manusmriti.json"), "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
shutil.copy(src, os.path.join(out, "manusmriti.md"))
# The empty sheets, as files to fill in, each with a schema that finds missing lines. "open" is always allowed and always means: no start yet.
sheets = {"solution_sheet": "Solution sheet", "agent_sheet": "Agent sheet", "job_card": "Job card", "job_card_extra": "Extra lines for a job card"}
enums = {"damage_level": ["small", "medium", "large", "open"], "autonomy_level": ["T0", "T1", "T2", "T3", "open"],
         "goal_width": [1, 2, 3, "open"], "depth": [1, 2, 3, "open"], "safe_to_repeat": [True, False, "yes", "no", "open"]}
os.makedirs(os.path.join(out, "sheets"), exist_ok=True)
for file, title in sheets.items():
    blank = re.search(r"```yaml\n(.*?)```", section(title, 3), re.S)[1]
    keys = list(yaml.safe_load(blank))
    extra = file == "job_card_extra"
    def shape(key, v, top=True):
        if key in enums: return {"enum": enums[key]}
        if isinstance(v, dict) and v and not extra:   # a group: every line in it is needed, or the whole group is "open"
            return {"anyOf": [{"const": "open"}, {"type": "object", "required": list(v), "properties": {k: shape(k, x, False) for k, x in v.items()}}]}
        return {"not": {"enum": [None, ""]}}
    tree = yaml.safe_load(blank)
    schema = {"$schema": "https://json-schema.org/draft/2020-12/schema", "title": title, "description": f"Manusmriti Standard, draft 0.9, source {version}. Finds missing lines. It cannot judge whether an answer is right.",
      "type": "object", "required": [] if extra else keys, "properties": {k: shape(k, v) for k, v in tree.items()}}
    open(os.path.join(out, "sheets", file + ".yaml"), "w", encoding="utf-8", newline="\n").write(blank)
    json.dump(schema, open(os.path.join(out, "sheets", file + ".schema.json"), "w", encoding="utf-8", newline="\n"), indent=1)
    filled = re.search(rf"(?ms)^### {title.split(' for ')[0] if not extra else 'NONE'}, filled in\n(.*?)```yaml\n(.*?)```", text)
    if filled:
        import jsonschema
        errors = [e.message for e in jsonschema.Draft202012Validator(schema).iter_errors(json.loads(json.dumps(yaml.safe_load(filled[2]), default=str)))]
        print(title, "filled example:", "OK" if not errors else errors)
        if errors: sys.exit("STOP: the filled example and the empty sheet differ")
rules = sum(len(p["rules"]) for p in processes)
start = open(os.path.join(os.path.dirname(os.path.abspath(src)), "START_FOR_AI.src.md"), encoding="utf-8").read()
for n in set(re.findall(r"\((\d\.\d)", start)):
    if n not in {p["id"] for p in processes}: sys.exit(f"STOP: start page names {n}, which does not exist")
open(os.path.join(out, "START_FOR_AI.md"), "w", encoding="utf-8", newline="\n").write(start + f"\nVersion: draft 0.9, source {version}. {len(processes)} processes. {rules + len(data["role_rules"]) + len(data["architect_rules"]) + len(data["agent_life_rules"]) + len(data["goal_rules"])} numbered rules, {rules} of them in the processes.\n")
print("OK", version, len(processes), "processes", rules, "rules", len(data["principles"]), "principles", len(blocks), "blocks", len(data["agent_states"]), "states", len(data["damage_levels"]), "damage levels")
