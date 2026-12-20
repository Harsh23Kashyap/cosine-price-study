"""Write CLAIMS.md from claims.json (the source of truth)."""
import json
import os

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEAD = ("# Claims\n\nEvery sentence and number that may appear on the site or in the email, with its evidence label and pointers. "
        "Source of truth: claims.json; this file is generated from it. Numbers are model outputs of the released Cosine code at draw stream 0 "
        "unless a claim says otherwise. C24 to C32 come from the run under AMENDMENT-1.md; C33 to C45 and C50 to C53 from AMENDMENT-2.md "
        "and its checks; C46 and C47 from the build check; C48 and C49 from the 2026 price-basis comparison.\n")


def main():
    with open(os.path.join(PKG, "claims.json")) as f:
        claims = json.load(f)["claims"]
    parts = [HEAD]
    for c in claims:
        ev = "; ".join(f"`{e}`" for e in c["evidence"])
        dv = ", ".join(f"`{v}`" for v in c.get("display_values", []))
        parts.append(f"\n## {c['id']}\n\n{c['text']}\n\n- Label: {c['label']}\n- Evidence: {ev}\n- Display values: {dv}\n")
    with open(os.path.join(PKG, "CLAIMS.md"), "w") as f:
        f.write("".join(parts))


if __name__ == "__main__":
    main()
