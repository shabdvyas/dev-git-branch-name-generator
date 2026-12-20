# Git Branch Name Generator
# Clean, valid branch names from titles, types and ticket ids.
import re

TYPES = {"feature": "feature", "feat": "feature", "fix": "fix",
         "bugfix": "bugfix", "hotfix": "hotfix", "release": "release",
         "chore": "chore", "docs": "docs", "refactor": "refactor",
         "experiment": "experiment", "spike": "spike"}
STOP_WORDS = {"the", "a", "an", "to", "for", "of", "and", "in", "on"}

def slugify(title, max_words=6, max_length=48):
    words = re.findall(r"[a-z0-9]+", title.lower())
    words = [w for w in words if w not in STOP_WORDS] or words
    slug = "-".join(words[:max_words])
    slug = slug[:max_length].rstrip("-")
    return slug or "untitled"

def validate_ref(name):
    # Simplified git check-ref-format rules with friendly messages.
    problems = []
    if not name:
        problems.append("empty name")
    if name.startswith(("/", "-", ".")):
        problems.append("must not start with /, - or .")
    if name.endswith(("/", ".lock")):
        problems.append("must not end with / or .lock")
    if ".." in name:
        problems.append("must not contain ..")
    if "//" in name:
        problems.append("must not contain //")
    if re.search(r"[\s~^:?*\[\\]", name):
        problems.append("contains illegal character (space ~ ^ : ? * [ \\)")
    if "@{" in name or name == "@":
        problems.append("must not contain @{ or be a lone @")
    if any(part.startswith(".") for part in name.split("/")):
        problems.append("path parts must not start with .")
    return problems

def generate(title, branch_type="feature", ticket=None, author=None):
    prefix = TYPES.get(branch_type.lower())
    if prefix is None:
        raise ValueError(f"unknown branch type: {branch_type}")
    slug = slugify(title)
    parts = [prefix]
    if ticket:
        clean_ticket = re.sub(r"[^A-Za-z0-9-]", "", ticket).upper()
        parts.append(clean_ticket)
    if author:
        parts.append(slugify(author, max_words=2))
    parts.append(slug)
    name = "/".join(parts[:1] + ["-".join(parts[1:])]) if len(parts) > 1 else slug
    problems = validate_ref(name)
    if problems:
        raise ValueError("; ".join(problems))
    return name

def alternatives(title, branch_type="feature", ticket=None):
    base = generate(title, branch_type, ticket)
    short = f"{TYPES[branch_type.lower()]}/{slugify(title, max_words=3)}"
    dated = f"{base}-2026-12"
    return list(dict.fromkeys([base, short, dated]))

def batch(requests, existing=()):
    taken = set(existing)
    results = []
    for request in requests:
        name = generate(**request)
        candidate, suffix = name, 2
        while candidate in taken:
            candidate = f"{name}-{suffix}"
            suffix += 1
        taken.add(candidate)
        results.append(candidate)
    return results

def main():
    examples = [
        {"title": "Add UPI QR code to the payment page",
         "branch_type": "feature", "ticket": "SCM-42"},
        {"title": "Fix cart total rounding on mobile",
         "branch_type": "fix", "ticket": "SCM-57"},
        {"title": "Update README screenshots for the new theme",
         "branch_type": "docs"},
        {"title": "Experiment with a 3D radio on the home page",
         "branch_type": "experiment", "author": "Shabd"},
    ]
    for name in batch(examples, existing=["docs/update-readme-screenshots-new-theme"]):
        print(name, " valid:", not validate_ref(name))
    print("\nAlternatives:", alternatives("Add UPI QR code to payment page"))
    print("Bad name check:", validate_ref("feature/bad name..lock"))

if __name__ == "__main__":
    main()
