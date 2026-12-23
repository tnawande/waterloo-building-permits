"""Step 1. Clean the city's CSV and split it into tables.

Usage: python3 clean.py raw/City_of_Waterloo_Building_Permits.csv

Writes data/*.csv. Those files are already in the repo, so you only need
this script to refresh the data with a newer download.
"""
import csv
import re
import sys
from datetime import datetime
from pathlib import Path

DATA = Path(__file__).parent / "data"

# Permits with no known address are all filed under this one.
PLACEHOLDER_ADDRESS = "715 CONSERVATION DR"
CITY_HALL = "100 REGINA ST S"

# "110 ERB ST W 502" -> "ERB ST W" (drops the house number and unit)
STREET = re.compile(
    r"^\d+[A-Z]?(?:-\d+)? "
    r"(.+? (?:ST|AVE|DR|RD|CRES|CRT|PL|BLVD|LANE|WAY|CIR|TRAIL|PKWY|CLOSE|GATE|TERR|HTS|SQ"
    r"|MEWS|WALK|GREEN|RUN|HILL|RIDGE|GROVE|PARK|COMMON|LN|PATH|LOOP|CROSS|LINE|CROSSING)"
    r"(?: [NSEW])?)(?: .*)?$"
)


def is_test_permit(row, address):
    """City staff try out their permit software with fake permits. Find them."""
    text = row["DESCRIPTN"].lower()
    if address.startswith(CITY_HALL):
        # Nobody is building homes at City Hall, so any residential permit there is a test.
        return row["PERMITTYPE"] in ("RE", "MX", "PRE", "PMX") or "test" in text or "sfs" in text
    if address == PLACEHOLDER_ADDRESS:
        return text.startswith(("test permit", "test dc"))
    return False


def housing_type(name):
    """Group the city's building types into four kinds of housing. None = not housing."""
    if "Single Detached" in name or "Semi-Detached" in name or "Detached House" in name:
        return "House"
    if "Townhouse" in name or "Terrace" in name:
        return "Townhouse"
    if "Duplex" in name or "Triplex" in name:
        return "Duplex/triplex"
    if "Apartment" in name or "Multi-Unit" in name or "/Residential" in name or name == "Residential/Commercial":
        return "Apartment"
    return None


def number(text, kind=float):
    return kind(float(text)) if text else None


def write(name, header, rows):
    with open(DATA / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)
    print(f"{name}: {len(rows)} rows")


def main(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        raw = list(csv.DictReader(f))
    print(f"raw file: {len(raw)} rows")

    removed = {"duplicate": 0, "test permit": 0, "no issue date": 0}
    seen = set()
    addresses, permit_types, building_types, work_types, permits = {}, {}, {}, {}, []

    for row in raw:
        address = " ".join(row["ADDRESS"].split())

        if row["PERMIT_ID"] in seen:
            removed["duplicate"] += 1
            continue
        seen.add(row["PERMIT_ID"])
        if is_test_permit(row, address):
            removed["test permit"] += 1
            continue
        if not row["ISSUEDATE"]:
            removed["no issue date"] += 1
            continue

        # Blank and placeholder addresses become NULL.
        address_id = None
        if address and address != PLACEHOLDER_ADDRESS:
            address_id = int(row["ADDRESS_ID"])
            match = STREET.match(address)
            addresses[address_id] = (address_id, address, match.group(1) if match else None)

        value = number(row["CONTRVALUE"])
        if value == 0 or row["PERMIT_ID"] == "16745":
            value = None  # 16745 is a 1999 foundation permit entered as $2.835 billion
        units = number(row["UNITS"], int)
        if units is not None and units < 0:
            units = None

        permit_types[row["PERMITTYPE"]] = (row["PERMITTYPE"], row["PERMITDESC"])
        building_types[int(row["SUBCODE"])] = (int(row["SUBCODE"]), row["SUBDESC"], housing_type(row["SUBDESC"]))
        work_types[int(row["WORKCODE"])] = (int(row["WORKCODE"]), row["WORKDESC"])

        issued = datetime.strptime(row["ISSUEDATE"], "%m/%d/%Y %I:%M:%S %p").date()
        permits.append((int(row["PERMIT_ID"]), address_id, row["PERMITTYPE"], int(row["SUBCODE"]),
                        int(row["WORKCODE"]), row["STATUS"], issued.isoformat(), value, units))

    print("removed:", removed)
    DATA.mkdir(exist_ok=True)
    write("addresses", ["address_id", "address", "street"], sorted(addresses.values()))
    write("permit_types", ["permit_type", "name"], sorted(permit_types.values()))
    write("building_types", ["building_code", "name", "housing_type"], sorted(building_types.values()))
    write("work_types", ["work_code", "name"], sorted(work_types.values()))
    write("permits", ["permit_id", "address_id", "permit_type", "building_code", "work_code",
                      "status", "issue_date", "value", "units"], sorted(permits))


if __name__ == "__main__":
    main(sys.argv[1])
