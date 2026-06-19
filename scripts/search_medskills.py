#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
from pathlib import Path


INDEX_ROOT = Path(__file__).resolve().parents[1]
REPO_SKILLS = INDEX_ROOT / "medskills" / "skills"
TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9_-]+", re.IGNORECASE)
DOMAIN_KEYWORDS = {
    "临床": {
        "clinical",
        "patient",
        "diagnosis",
        "diagnostic",
        "soap",
        "case",
        "report",
        "ehr",
        "fhir",
        "radiology",
        "pathology",
        "trial",
        "oncology",
        "hospital",
        "discharge",
        "symptom",
    },
    "生信": {
        "bio",
        "rna",
        "rnaseq",
        "scrna",
        "single-cell",
        "single",
        "cell",
        "atac",
        "chipseq",
        "vcf",
        "variant",
        "gwas",
        "genome",
        "genomics",
        "anndata",
        "omics",
        "proteomics",
        "metabolomics",
        "spatial",
        "fastq",
        "bam",
    },
    "药物": {
        "drug",
        "compound",
        "target",
        "admet",
        "chem",
        "chemical",
        "chembl",
        "pharma",
        "pharmacology",
        "pharmacovigilance",
        "docking",
        "binding",
        "ligand",
        "repurposing",
        "toxicity",
        "molecule",
        "antibody",
        "protein",
    },
    "法规": {
        "fda",
        "iso",
        "iec",
        "regulatory",
        "regulation",
        "compliance",
        "qms",
        "risk",
        "mdr",
        "qsr",
        "gxp",
        "hipaa",
        "part-11",
        "part11",
        "audit",
        "device",
        "62304",
        "14971",
        "13485",
    },
}


def read_frontmatter(skill_md: Path) -> tuple[str, str]:
    name = ""
    description = ""
    try:
        text = skill_md.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return name, description

    if not text.startswith("---"):
        return name, description

    parts = text.split("---", 2)
    if len(parts) < 3:
        return name, description

    for line in parts[1].splitlines():
        if line.startswith("name:"):
            name = line.split(":", 1)[1].strip()
        elif line.startswith("description:"):
            description = line.split(":", 1)[1].strip()
    return name, description


def tokenize(text: str) -> list[str]:
    tokens = []
    for raw in TOKEN_RE.findall(text.lower()):
        token = raw.lower().replace("_", "-")
        tokens.append(token)
        tokens.extend(part for part in token.split("-") if part)
    return tokens


def infer_domains(tokens: list[str]) -> list[tuple[str, int]]:
    scores = []
    token_set = set(tokens)
    for domain, keywords in DOMAIN_KEYWORDS.items():
        score = 0
        for token in token_set:
            if token in keywords:
                score += 3
            elif len(token) >= 6 and any(keyword in token for keyword in keywords):
                score += 1
        scores.append((domain, score))
    scores.sort(key=lambda item: (-item[1], item[0]))
    return scores


def skill_domains(slug: str, name: str, description: str) -> set[str]:
    tokens = tokenize(" ".join([slug, name, description]))
    scored = infer_domains(tokens)
    if not scored or scored[0][1] <= 0:
        return {"生信"} if slug.startswith("bio-") else set()

    routed = {scored[0][0]}
    if len(scored) > 1 and scored[1][1] >= max(3, scored[0][1] - 1):
        routed.add(scored[1][0])
    return routed


def score_skill(query_tokens: list[str], slug: str, name: str, description: str) -> int:
    slug_tokens = set(tokenize(slug))
    name_tokens = set(tokenize(name))
    desc_tokens = set(tokenize(description))

    score = 0
    for token in query_tokens:
        if token in slug_tokens:
            score += 8
        if token in name_tokens:
            score += 6
        if token in desc_tokens:
            score += 3
        if any(token in candidate for candidate in slug_tokens):
            score += 2
        if any(token in candidate for candidate in name_tokens):
            score += 1

    joined = f"{slug} {name} {description}".lower()
    query_text = " ".join(query_tokens)
    if query_text and query_text in joined:
        score += 10
    return score


def routed_domains(query_tokens: list[str], explicit_domain: str | None) -> list[str]:
    if explicit_domain:
        return [explicit_domain]

    scored = infer_domains(query_tokens)
    if not scored or scored[0][1] <= 0:
        return []

    chosen = [scored[0][0]]
    if len(scored) > 1 and scored[1][1] >= max(2, scored[0][1] - 1):
        chosen.append(scored[1][0])
    return chosen


def iter_skills():
    for entry in sorted(REPO_SKILLS.iterdir()):
        if not entry.is_dir():
            continue
        skill_md = entry / "SKILL.md"
        if not skill_md.exists():
            continue
        name, description = read_frontmatter(skill_md)
        yield entry.name, skill_md, name, description


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Search local medical skills and print the most relevant matches."
    )
    parser.add_argument("query", help="Natural language query")
    parser.add_argument("--limit", type=int, default=10, help="Max results to print")
    parser.add_argument(
        "--domain",
        choices=sorted(DOMAIN_KEYWORDS),
        help="Restrict search to one top-level domain",
    )
    args = parser.parse_args()

    query_tokens = tokenize(args.query)
    if not query_tokens:
        print("Empty query")
        return 1

    domains = routed_domains(query_tokens, args.domain)
    route_scores = infer_domains(query_tokens)
    if route_scores:
        score_text = ", ".join(f"{domain}:{score}" for domain, score in route_scores)
        print(f"route_scores={score_text}")
    if domains:
        print(f"route={','.join(domains)}")
    else:
        print("route=全库回退")

    scored = []
    for slug, skill_md, name, description in iter_skills():
        matched_domains = skill_domains(slug, name, description)
        if domains and matched_domains and not matched_domains.intersection(domains):
            continue
        score = score_skill(query_tokens, slug, name, description)
        if domains and matched_domains.intersection(domains):
            score += 8
        if score > 0:
            scored.append((score, slug, skill_md, name, description, matched_domains))

    scored.sort(key=lambda item: (-item[0], item[1]))
    if not scored:
        print("No matching skills found.")
        return 0

    for idx, (score, slug, skill_md, name, description, matched_domains) in enumerate(
        scored[: args.limit], start=1
    ):
        print(f"{idx}. score={score} slug={slug}")
        print(f"   path={skill_md}")
        if matched_domains:
            print(f"   domains={','.join(sorted(matched_domains))}")
        if name:
            print(f"   name={name}")
        if description:
            print(f"   description={description}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
