"""Compare the code's hourly rates with 2026 public commitment and on-demand rates for the same 13 VM types.

Usage: python3 scripts/compare_reserved_prices.py
Inputs (fetched 2026-12-15, no login, key or paid call):
  private/prices-raw/aws-ec2-offer-use1-r5d-rows.csv  r5d rows of the AWS bulk price list CSV for us-east-1
  private/prices-raw/azure-ev3-eastus-all-E<k>.json   Azure Retail Prices API, every price type, one Ev3 SKU in eastus
  private/prices-raw/azure-reservation-eastus-p1.json Azure Retail Prices API, priceType Reservation, Standard_E* in eastus
Output: results/price-basis-2026.json (authored diagnostic). GCP is not compared.
"""
import csv
import hashlib
import json
import os

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(PKG, "private", "prices-raw")
AWS_VMS = ("r5d.large", "r5d.xlarge", "r5d.2xlarge", "r5d.4xlarge", "r5d.12xlarge", "r5d.24xlarge")
AWS_CODE = (0.091, 0.182, 0.364, 0.727, 2.181, 4.362)
AZ_SIZES = (2, 4, 8, 16, 20, 32, 64)
AZ_CODE = (0.0782, 0.1564, 0.3128, 0.6256, 0.7409, 1.2512, 2.5024)
AWS_FULL_SHA256 = "134cbc513b0ba674ad43a0bd9d01bc9b79b87750706de563c0ac3f07c69050cd"


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def aws_rates():
    path = os.path.join(RAW, "aws-ec2-offer-use1-r5d-rows.csv")
    with open(path) as f:
        rows = list(csv.reader(f))
    meta = {r[0]: r[1] for r in rows[:5] if len(r) == 2}
    head = {k: i for i, k in enumerate(rows[5])}
    keep = {"Operating System": "Linux", "Tenancy": "Shared", "Pre Installed S/W": "NA",
            "CapacityStatus": "Used", "License Model": "No License required", "Unit": "Hrs"}
    found = {}
    for r in rows[6:]:
        if any(r[head[k]] != v for k, v in keep.items()):
            continue
        term = (r[head["TermType"]], r[head["LeaseContractLength"]], r[head["PurchaseOption"]], r[head["OfferingClass"]])
        found.setdefault(r[head["Instance Type"]], {})[term] = float(r[head["PricePerUnit"]])
    out = []
    for vm, code in zip(AWS_VMS, AWS_CODE):
        t = found[vm]
        ri = t[("Reserved", "1yr", "No Upfront", "standard")]
        od = t[("OnDemand", "", "", "")]
        out.append({"vm": vm, "code_rate": code, "reserved_1yr_standard_no_upfront": ri,
                    "reserved_1yr_convertible_no_upfront": t[("Reserved", "1yr", "No Upfront", "convertible")],
                    "on_demand": od, "reserved_over_code": ri / code, "code_over_on_demand": code / od})
    return out, {"publication_date": meta.get("Publication Date"), "version": meta.get("Version"),
                 "full_csv_sha256": AWS_FULL_SHA256, "rows_file_sha256": sha(path)}


def azure_rates():
    out, hashes = [], {}
    for k, code in zip(AZ_SIZES, AZ_CODE):
        path = os.path.join(RAW, f"azure-ev3-eastus-all-E{k}.json")
        hashes[os.path.basename(path)] = sha(path)
        with open(path) as f:
            items = json.load(f)["Items"]
        linux = [i for i in items if "Windows" not in i["productName"] and i["skuName"] == f"E{k} v3"]
        payg = [i for i in linux if i["type"] == "Consumption"]
        reserved = [i for i in linux if i["type"] == "Reservation"]
        assert len(payg) == 1, (k, len(payg))
        sp1 = [s["retailPrice"] for s in payg[0].get("savingsPlan", []) if s["term"] == "1 Year"]
        out.append({"vm": f"E{k} v3", "code_rate": code, "pay_as_you_go": payg[0]["retailPrice"],
                    "reservation_rows": len(reserved), "savings_plan_1yr": sp1[0] if sp1 else None,
                    "savings_plan_1yr_over_code": sp1[0] / code if sp1 else None,
                    "code_over_pay_as_you_go": code / payg[0]["retailPrice"]})
    path = os.path.join(RAW, "azure-reservation-eastus-p1.json")
    hashes[os.path.basename(path)] = sha(path)
    with open(path) as f:
        listing = json.load(f)["Items"]
    ev3 = sum(1 for i in listing if i["armSkuName"] in {f"Standard_E{k}_v3" for k in AZ_SIZES})
    return out, {"reservation_listing_items": len(listing), "reservation_listing_ev3_items": ev3, "sha256": hashes}


def main():
    aws, aws_meta = aws_rates()
    az, az_meta = azure_rates()
    ratios = [a["reserved_over_code"] for a in aws]
    sp = [a["savings_plan_1yr_over_code"] for a in az]
    result = {
        "label": "authored diagnostic",
        "fetched": "2026-12-15",
        "sources": {
            "aws": "https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEC2/current/us-east-1/index.csv",
            "azure": "https://prices.azure.com/api/retail/prices?api-version=2023-01-01-preview",
        },
        "aws_us_east_1": aws, "aws_meta": aws_meta,
        "azure_eastus": az, "azure_meta": az_meta,
        "summary": {
            "aws_vm_types": len(aws),
            "aws_reserved_equal_code": sum(1 for a in aws if abs(a["reserved_over_code"] - 1) < 1e-9),
            "aws_reserved_over_code_min": min(ratios), "aws_reserved_over_code_max": max(ratios),
            "aws_max_abs_change": max(abs(r - 1) for r in ratios),
            "aws_code_over_on_demand_min": min(a["code_over_on_demand"] for a in aws),
            "aws_code_over_on_demand_max": max(a["code_over_on_demand"] for a in aws),
            "azure_vm_types": len(az),
            "azure_vm_types_with_reservation_rows": sum(1 for a in az if a["reservation_rows"] > 0),
            "azure_savings_plan_over_code_min": min(sp), "azure_savings_plan_over_code_max": max(sp),
            "gcp_compared": False,
        },
    }
    with open(os.path.join(PKG, "results", "price-basis-2026.json"), "w") as f:
        json.dump(result, f, indent=1)
    print(json.dumps(result["summary"], indent=1))


if __name__ == "__main__":
    main()
