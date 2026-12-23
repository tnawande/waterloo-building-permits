-- One fact table (permits) with four lookup tables around it.

CREATE TABLE addresses (
    address_id    INTEGER PRIMARY KEY,
    address       TEXT NOT NULL,
    street        TEXT
);

CREATE TABLE permit_types (
    permit_type   TEXT PRIMARY KEY,
    name          TEXT NOT NULL
);

CREATE TABLE building_types (
    building_code INTEGER PRIMARY KEY,
    name          TEXT NOT NULL,
    housing_type  TEXT              -- House, Townhouse, Duplex/triplex, Apartment. NULL if not housing.
);

CREATE TABLE work_types (
    work_code     INTEGER PRIMARY KEY,
    name          TEXT NOT NULL     -- New, Addition, InteriorWork, ...
);

CREATE TABLE permits (
    permit_id     INTEGER PRIMARY KEY,
    address_id    INTEGER REFERENCES addresses(address_id),   -- NULL if the address is unknown
    permit_type   TEXT    NOT NULL REFERENCES permit_types(permit_type),
    building_code INTEGER NOT NULL REFERENCES building_types(building_code),
    work_code     INTEGER NOT NULL REFERENCES work_types(work_code),
    status        TEXT    NOT NULL,
    issue_date    TEXT    NOT NULL,  -- YYYY-MM-DD
    value         REAL,              -- construction value in dollars, NULL if missing
    units         INTEGER            -- homes on the permit, NULL if missing
);

CREATE INDEX idx_permits_date ON permits(issue_date);
CREATE INDEX idx_permits_address ON permits(address_id);

-- Every permit for brand new housing. Queries 2, 3, 4 and 6 all start from this.
-- Leaves out additions, renovations and conversions, because their unit counts
-- often describe homes that already existed.
CREATE VIEW new_housing AS
SELECT p.permit_id,
       p.address_id,
       p.issue_date,
       CAST(strftime('%Y', p.issue_date) AS INTEGER) AS year,
       b.name AS building_type,
       b.housing_type,
       p.units,
       p.value
FROM permits p
JOIN building_types b ON b.building_code = p.building_code
JOIN work_types w     ON w.work_code = p.work_code
WHERE w.name IN ('New', 'NewShellOnly')
  AND b.housing_type IS NOT NULL
  AND p.units > 0;
