"""Build data/prices-2026.csv from the public price files fetched on 2026-12-09 (kept under private/prices-raw)."""
import csv
import gzip
import hashlib
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(PKG, "private", "prices-raw")
AWS_FILES = {
    "aws-us-east-1": "aws-ec2-ondemand-use1.json",
    "aws-us-east-2": "aws-ec2-ondemand-USEastOhio.json",
    "aws-us-west-1": "aws-ec2-ondemand-USWestNCalifornia.json",
    "aws-us-west-2": "aws-ec2-ondemand-USWestOregon.json",
}
AWS_URL = "https://b0.p.awsstatic.com/pricing/2.0/meteredUnitMaps/ec2/USD/current/ec2-ondemand-without-sec-sel/<region>/Linux/index.json"
AZURE_FILE = "azure-ev3-allregions-consumption.json"
AZURE_URL = "https://prices.azure.com/api/retail/prices?api-version=2023-01-01-preview (filter: serviceName, priceType Consumption, armSkuName Standard_E*_v3)"
AZURE_US = ("eastus", "eastus2", "eastus3", "centralus", "northcentralus", "southcentralus", "westcentralus", "westus", "westus2", "westus3")


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def rows():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from reprice import VM_NAMES
    aws_names, azure_names = set(VM_NAMES[0]), {n: "Standard_" + n.replace(" ", "_") for n in VM_NAMES[2]}
    out = []
    for scen, fn in AWS_FILES.items():
        d = json.loads(gzip.decompress(open(os.path.join(RAW, fn), "rb").read()))
        for region in d["regions"].values():
            for item in region.values():
                if item.get("Instance Type") in aws_names and item.get("Operating System") == "Linux":
                    out.append({"scenario": scen, "provider": "AWS", "vm": item["Instance Type"], "hourly_usd": float(item["price"])})
    items = json.load(open(os.path.join(RAW, AZURE_FILE)))
    for item in items:
        if item["armRegionName"] not in AZURE_US or item["currencyCode"] != "USD" or item["type"] != "Consumption":
            continue
        if "Windows" in item["productName"] or "Spot" in item["skuName"] or "Low Priority" in item["skuName"]:
            continue
        for name, sku in azure_names.items():
            if item["armSkuName"] == sku:
                out.append({"scenario": "azure-" + item["armRegionName"], "provider": "AZURE", "vm": name, "hourly_usd": float(item["retailPrice"])})
    return sorted(out, key=lambda r: (r["scenario"], r["vm"]))


def main():
    data = rows()
    os.makedirs(os.path.join(PKG, "data"), exist_ok=True)
    with open(os.path.join(PKG, "data", "prices-2026.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["scenario", "provider", "vm", "hourly_usd"])
        w.writeheader()
        w.writerows(data)
    manifest = {"fetched": "2026-12-09", "aws_url_pattern": AWS_URL, "azure_url": AZURE_URL,
                "raw_sha256": {fn: sha(os.path.join(RAW, fn)) for fn in list(AWS_FILES.values()) + [AZURE_FILE]},
                "csv_sha256": sha(os.path.join(PKG, "data", "prices-2026.csv")), "rows": len(data)}
    with open(os.path.join(PKG, "data", "prices-2026.manifest.json"), "w") as f:
        json.dump(manifest, f, indent=1)
    print(json.dumps(manifest, indent=1))


if __name__ == "__main__":
    main()
