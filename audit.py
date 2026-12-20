"""Audit fictional IPv4 host plans offline; no scanning or network requests."""
import argparse
import csv
import ipaddress
import json
from collections import defaultdict

def audit(rows):
    issues = []
    records = []
    seen_names = set()
    addresses = defaultdict(list)
    for i, row in enumerate(rows, 2):
        name = row.get("host", "").strip()
        segment = row.get("segment", "").strip()
        try:
            if not name or not segment or name in seen_names:
                raise ValueError("Missing/duplicate host or missing segment")
            iface = ipaddress.IPv4Interface(row["cidr"])
            router = ipaddress.IPv4Address(row["gateway"])
            ipaddress.IPv4Address(row["dns"])
        except (ValueError, KeyError, TypeError) as exc:
            issues.append({"host": name or f"row {i}", "issue": f"Invalid input: {exc}"})
            continue
        seen_names.add(name)
        subnet = iface.network
        addresses[(segment, iface.ip)].append(name)
        if subnet.prefixlen < 31 and iface.ip in (subnet.network_address, subnet.broadcast_address):
            issues.append({"host": name, "issue": "Host uses network or broadcast address"})
        if (router not in subnet or router == iface.ip or subnet.prefixlen == 32 or
                (subnet.prefixlen < 31 and router in (subnet.network_address, subnet.broadcast_address))):
            issues.append({"host": name, "issue": "Invalid directly connected gateway"})
        records.append({"host": name, "segment": segment, "subnet": str(subnet)})
    for (segment, ip), names in addresses.items():
        if len(names) > 1:
            issues.append({"host": ", ".join(names), "issue": f"Duplicate IP {ip} in segment {segment}"})
    return {"valid_records": len(records), "records": records, "issues": issues,
            "status": "REVIEW" if issues else "OK"}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan", help="CSV containing host,segment,cidr,gateway,dns")
    args = p.parse_args()
    try:
        with open(args.plan, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            if not {"host", "segment", "cidr", "gateway", "dns"}.issubset(reader.fieldnames or []):
                raise ValueError("Required columns: host, segment, cidr, gateway, dns")
            report = audit(reader)
    except (OSError, ValueError) as exc:
        p.error(str(exc))
    print(json.dumps(report, indent=2))
    return int(bool(report["issues"]))

if __name__ == "__main__":
    raise SystemExit(main())
