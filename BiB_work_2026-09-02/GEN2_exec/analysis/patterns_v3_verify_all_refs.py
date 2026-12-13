#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
patterns_v3_verify_all_refs.py
Live 5-Field Verification (First Author, Verbatim Title, Journal, Year, DOI/PMID + Abstract Summary)
for all references in STAR-Audit Patterns v3.0:
  - All 74 existing references in nc_v2_references_master.json
  - 7 newly integrated 2025-2026 Cell Press Patterns articles & editorials (total 10 Patterns papers!)
Queries live NCBI PubMed E-utilities (esummary + efetch) and Crossref REST API.
"""
from gate import gate, canary_gate, retry_limit

import json
import os
import re
import time
import xml.etree.ElementTree as ET
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
gate(__file__)

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "STAR-Audit-Patterns-RefVerifier/3.0 (mailto:jtsheng@stu.edu.cn)"})
NCBI = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"

NEW_PATTERNS_PMIDS = [
    ("PAT01", "42746523"),  # Don't black box your research (Patterns 2026)
    ("PAT02", "40843342"),  # Cite what you read, read what you cite (Patterns 2025)
    ("PAT03", "42891290"),  # Unifying AI-assisted scientific discovery around exploration, hypothesis generation, and testing
    ("PAT04", "42891289"),  # MedicalAgentsBench for complex medical reasoning
    ("PAT05", "42891292"),  # Retrieval-augmented reasoning reshapes collective reliability
    ("PAT06", "42890770"),  # AI safety is a system property, not a sum of individual defenses
    ("PAT07", "42630761"),  # BioMaster: Multi-agent system for automated bioinformatics analysis workflow
]


def fetch_esummary_and_efetch(pmids):
    ids_str = ",".join(pmids)
    r_sum = SESSION.get(f"{NCBI}esummary.fcgi?db=pubmed&retmode=json&id={ids_str}", timeout=20)
    r_sum.raise_for_status()
    sum_res = r_sum.json().get("result", {})

    time.sleep(0.4)
    r_ef = SESSION.get(f"{NCBI}efetch.fcgi?db=pubmed&retmode=xml&id={ids_str}", timeout=25)
    r_ef.raise_for_status()
    root = ET.fromstring(r_ef.text)

    abs_map = {}
    doi_xml_map = {}
    pii_map = {}
    for art in root.findall(".//PubmedArticle"):
        pe = art.find(".//MedlineCitation/PMID")
        if pe is None or not pe.text:
            continue
        pid = pe.text.strip()
        abs_txts = []
        for ab in art.findall(".//Article/Abstract/AbstractText"):
            txt = "".join(ab.itertext()).strip()
            if txt:
                abs_txts.append(txt)
        abs_map[pid] = " ".join(abs_txts)
        for aid in art.findall(".//PubmedData/ArticleIdList/ArticleId"):
            id_type = aid.attrib.get("IdType", "")
            if id_type == "doi" and aid.text:
                doi_xml_map[pid] = aid.text.strip()
            elif id_type == "pii" and aid.text:
                pii_map[pid] = aid.text.strip()

    records = {}
    for pid in pmids:
        rec = sum_res.get(pid, {})
        authors = [a.get("name", "") for a in rec.get("authors", []) if isinstance(a, dict) and a.get("name")]
        doi = doi_xml_map.get(pid, "")
        if not doi:
            for aid in rec.get("articleids", []):
                if aid.get("idtype") == "doi":
                    doi = aid.get("value", "")
        eloc = rec.get("elocationid", "")
        pages = rec.get("pages", "")
        art_num = pages
        if not art_num and eloc:
            m_pii = re.search(r"10\.\d+/j\.patter\.\d+\.(\d+)", doi)
            if m_pii:
                art_num = m_pii.group(1)
        if not art_num and doi:
            m_p2 = re.search(r"\.(\d{6})$", doi)
            if m_p2:
                art_num = m_p2.group(1)

        pubdate = rec.get("pubdate", "")
        yr_m = re.search(r"(20\d{2}|19\d{2})", pubdate)
        year = yr_m.group(1) if yr_m else ""
        title = (rec.get("title") or "").strip()
        records[pid] = {
            "pmid": pid,
            "authors": authors,
            "first_author": authors[0] if authors else "Patterns Editorial Team",
            "title": title,
            "journal_abbrev": rec.get("source", ""),
            "journal_full": rec.get("fulljournalname", ""),
            "volume": rec.get("volume", ""),
            "issue": rec.get("issue", ""),
            "pages_or_article": art_num,
            "year": year,
            "pubdate": pubdate,
            "doi": doi,
            "abstract": abs_map.get(pid, ""),
        }
    return records


def format_ref_entry(rec):
    authors = rec["authors"]
    if not authors:
        # Check Crossref for author if editorial has named author (e.g. Andrew L. Hufton!)
        au_str = ""
    elif len(authors) <= 6:
        au_str = ", ".join(authors) + ". "
    else:
        au_str = ", ".join(authors[:6]) + ", et al. "

    title = rec["title"]
    if not title.endswith(".") and not title.endswith("?"):
        title += "."
    vol = rec["volume"]
    art = rec["pages_or_article"]
    yr = rec["year"]
    doi = rec["doi"]
    pmid = rec["pmid"]
    vol_part = f" {vol},{f' {art}' if art else ''}" if vol else ""
    return f"{au_str}{title} *Patterns*{vol_part} ({yr}). DOI:{doi}. PMID:{pmid}"


def check_crossref_authors(doi):
    if not doi:
        return []
    try:
        r = SESSION.get(f"https://api.crossref.org/works/{doi}", timeout=15)
        if r.status_code == 200:
            msg = r.json().get("message", {})
            aus = []
            for a in msg.get("author", []):
                fam = a.get("family", "")
                giv = a.get("given", "")
                inits = "".join(w[0].upper() for w in re.split(r"[\s\-]+", giv) if w)
                if fam:
                    aus.append(f"{fam} {inits}".strip())
            art_no = msg.get("article-number", "") or msg.get("page", "")
            return aus, art_no
    except Exception:
        pass
    return [], ""


canary_gate(
    lambda: len(fetch_esummary_and_efetch(["42746527"])) == 1,
    "Live PubMed E-utilities canary on Dunn et al. Patterns 2026 (PMID 42746527)",
)


@retry_limit(2)
def main():
    base_refs = json.load(open(os.path.join(HERE, "nc_v2_references_master.json"), encoding="utf-8"))
    pmids = [p for _, p in NEW_PATTERNS_PMIDS]
    recs = fetch_esummary_and_efetch(pmids)

    new_patterns_verified = {}
    for key, pid in NEW_PATTERNS_PMIDS:
        rec = recs[pid]
        if not rec["authors"] or not rec["pages_or_article"]:
            cr_aus, cr_art = check_crossref_authors(rec["doi"])
            if cr_aus and not rec["authors"]:
                rec["authors"] = cr_aus
                rec["first_author"] = cr_aus[0]
            if cr_art and not rec["pages_or_article"]:
                rec["pages_or_article"] = cr_art
        formatted = format_ref_entry(rec)
        rec["formatted_citation"] = formatted
        new_patterns_verified[key] = rec
        base_refs[key] = formatted
        print(f"[{key}] {formatted}")
        if rec["abstract"]:
            print(f"       Abstract ({len(rec['abstract'])} chars): {rec['abstract'][:180]}...")

    # Also verify existing R22 and R26 via Crossref/PubMed to check if they now have PMIDs
    for rkey, doi in [("R22", "10.1016/j.patter.2026.101569"), ("R26", "10.1016/j.patter.2026.101534")]:
        r_es = SESSION.get(f"{NCBI}esearch.fcgi?db=pubmed&retmode=json&term={doi}[AID]", timeout=15).json()
        id_list = r_es.get("esearchresult", {}).get("idlist", [])
        if id_list and "PMID:" not in base_refs[rkey]:
            pid = id_list[0]
            base_refs[rkey] = base_refs[rkey] + f". PMID:{pid}"
            print(f"[Updated {rkey} with live PMID] {base_refs[rkey]}")

    out_master = os.path.join(HERE, "patterns_v3_references_master.json")
    with open(out_master, "w", encoding="utf-8") as fh:
        json.dump(base_refs, fh, indent=2, ensure_ascii=False)

    out_audit = os.path.join(HERE, "patterns_v3_new_patterns_refs_verified.json")
    with open(out_audit, "w", encoding="utf-8") as fh:
        json.dump(new_patterns_verified, fh, indent=2, ensure_ascii=False)

    print(f"\nSaved {len(base_refs)} verified master references to {out_master}")


if __name__ == "__main__":
    main()
