"""The invented company: calendar, people, roles, vendors and the chart of accounts.

Vindhya Components Ltd is a made-up mid-sized manufacturer with plants in Madhya Pradesh,
Maharashtra and Gujarat. Every name, PAN, GSTIN, bank account and address is generated.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta

import numpy as np

from ccm.gst import make_gstin

FY_START = date(2025, 4, 1)
FY_END = date(2026, 3, 31)

# Company holiday calendar for FY 2025-26 (the company works Monday to Saturday).
HOLIDAYS = {
    date(2025, 8, 15): "Independence Day",
    date(2025, 8, 27): "Ganesh Chaturthi",
    date(2025, 10, 2): "Gandhi Jayanti / Dussehra",
    date(2025, 10, 20): "Diwali",
    date(2025, 10, 21): "Diwali (Govardhan Puja)",
    date(2025, 11, 5): "Guru Nanak Jayanti",
    date(2025, 12, 25): "Christmas",
    date(2026, 1, 26): "Republic Day",
    date(2026, 3, 4): "Holi",
}

PLANTS = {"P100": "23", "P200": "27", "P300": "24"}  # plant -> GST state code

STATES = {
    "23": (["Indore", "Ujjain", "Bhopal", "Dewas", "Pithampur"], "45"),
    "27": (["Pune", "Nashik", "Mumbai", "Nagpur"], "41"),
    "24": (["Ahmedabad", "Vadodara", "Surat", "Rajkot"], "38"),
    "07": (["New Delhi"], "11"),
    "29": (["Bengaluru", "Mysuru"], "56"),
    "33": (["Chennai", "Coimbatore"], "60"),
    "08": (["Jaipur", "Kota", "Udaipur"], "30"),
}
STATE_WEIGHTS = {"23": 0.45, "27": 0.2, "24": 0.15, "07": 0.05, "29": 0.05, "33": 0.04, "08": 0.06}

FIRST = [
    "Aarav",
    "Aditi",
    "Akash",
    "Ananya",
    "Anil",
    "Arjun",
    "Deepa",
    "Farhan",
    "Gaurav",
    "Harsh",
    "Imran",
    "Ishita",
    "Kavita",
    "Kunal",
    "Lakshmi",
    "Manish",
    "Meera",
    "Mohit",
    "Neha",
    "Nikhil",
    "Pooja",
    "Pradeep",
    "Priya",
    "Rahul",
    "Rajesh",
    "Ritu",
    "Rohan",
    "Sagar",
    "Sameer",
    "Sanjay",
    "Shreya",
    "Sneha",
    "Suresh",
    "Tanvi",
    "Uday",
    "Varun",
    "Vikram",
    "Yash",
    "Zoya",
    "Ayesha",
]
LAST = [
    "Sharma",
    "Verma",
    "Patel",
    "Joshi",
    "Khan",
    "Iyer",
    "Nair",
    "Gupta",
    "Jain",
    "Agrawal",
    "Deshmukh",
    "Kulkarni",
    "Shah",
    "Mehta",
    "Rathore",
    "Chouhan",
    "Saxena",
    "Tiwari",
    "Pandey",
    "Qureshi",
    "Reddy",
    "Bhatt",
    "Malviya",
    "Dubey",
    "Soni",
]
V_PREFIX = [
    "Shree",
    "Sri",
    "Om",
    "Jai",
    "New",
    "Royal",
    "National",
    "Bharat",
    "Narmada",
    "Vindhya",
    "Malwa",
    "Shiva",
    "Ganesh",
    "Laxmi",
    "Balaji",
    "Sai",
    "Kaveri",
    "Sahyadri",
    "Annapurna",
    "Prime",
    "Apex",
    "Metro",
    "Unique",
    "Kshipra",
    "Satpura",
    "Rewa",
    "Chambal",
    "Avanti",
    "Mahakal",
    "Sanchi",
]
CATEGORIES = {
    "RAW": (["Steel", "Castings", "Polymers", "Alloys", "Metals"], ["HR coil", "CR sheet", "MS rod", "Aluminium ingot", "PP granules", "Copper wire"], 9.5),
    "PACK": (["Packaging", "Corrugators", "Cartons"], ["Corrugated box", "Stretch film", "Pallet", "Label roll"], 5.5),
    "MRO": (["Hardware", "Fasteners", "Tools", "Bearings", "Electricals"], ["Bearing 6204", "Hex bolt M12", "Cutting insert", "Contactor 32A", "V-belt"], 6.5),
    "CHEM": (["Chemicals", "Lubricants", "Coatings"], ["Cutting oil", "Primer", "Degreaser", "Hydraulic oil"], 7.0),
    "LOG": (["Logistics", "Transport", "Roadlines", "Carriers"], ["Freight - FTL", "Freight - part load"], 9.0),
    "SVC": (["Engineering", "Services", "Facility Services", "Infotech", "Consultants"], ["AMC visit", "Calibration", "Manpower supply", "IT support"], 9.0),
}
V_SUFFIX = ["Pvt Ltd", "Pvt Ltd", "LLP", "& Co", "Enterprises", "Ltd", "Industries"]
STREETS = ["MG", "Station", "Tilak", "Nehru", "Shivaji", "Ring", "AB", "Sapna Sangeeta", "Dewas", "Agra Bombay"]
AREAS = ["Vijay Nagar", "Freeganj", "Industrial Area", "Sector 3", "MIDC Phase 2", "GIDC Estate", "Palasia", "Rau", "Sanwer Road", "Nanakheda"]
BANKS = ["SBIN", "HDFC", "ICIC", "UTIB", "BARB", "PUNB", "KKBK", "CNRB"]

ACCOUNTS = [
    ("1100", "Cash on hand", "asset", False),
    ("1200", "Bank - current account A", "asset", False),
    ("1210", "Bank - current account B", "asset", False),
    ("1300", "Trade receivables", "asset", False),
    ("1400", "Inventory - raw material", "asset", False),
    ("1410", "Inventory - finished goods", "asset", False),
    ("1500", "Prepaid expenses", "asset", False),
    ("1600", "GST input credit", "asset", False),
    ("1700", "Advances to suppliers", "asset", False),
    ("1800", "Plant and machinery", "asset", False),
    ("1810", "Accumulated depreciation", "asset", False),
    ("2100", "Trade payables", "liability", False),
    ("2200", "GST output", "liability", False),
    ("2300", "TDS payable", "liability", False),
    ("2400", "Accrued expenses", "liability", False),
    ("2500", "Provision for bonus", "liability", False),
    ("2600", "Salaries payable", "liability", False),
    ("2900", "Suspense account", "liability", True),
    ("3100", "Share capital", "equity", False),
    ("3200", "Retained earnings", "equity", False),
    ("4100", "Sales - domestic", "revenue", False),
    ("4200", "Sales - export", "revenue", False),
    ("4300", "Other income", "revenue", False),
    ("4400", "Scrap sales", "revenue", False),
    ("5100", "Raw material consumed", "expense", False),
    ("5200", "Power and fuel", "expense", False),
    ("5300", "Repairs and maintenance", "expense", False),
    ("5400", "Freight outward", "expense", False),
    ("5500", "Rent", "expense", False),
    ("5600", "Professional fees", "expense", False),
    ("5700", "Salaries and wages", "expense", False),
    ("5800", "Travel", "expense", False),
    ("5900", "Miscellaneous expenses", "expense", False),
    ("5950", "Bad debts written off", "expense", False),
    ("6000", "Depreciation", "expense", False),
]

ROLES = {
    "Z_BUYER": ("Buyer", ["PO_CREATE"]),
    "Z_PURCH_LEAD": ("Purchase lead - approves POs up to 1 lakh", ["PO_APPROVE"]),
    "Z_PROC_MGR": ("Procurement manager - approves POs up to 5 lakh", ["PO_APPROVE"]),
    "Z_FIN_CTRL": ("Financial controller", ["PO_APPROVE", "JE_APPROVE"]),
    "Z_CFO": ("Chief financial officer", ["PO_APPROVE", "JE_APPROVE"]),
    "Z_STORES": ("Stores - goods receipt", ["GRN_POST"]),
    "Z_AP_CLERK": ("Accounts payable clerk", ["INVOICE_POST"]),
    "Z_TREASURY": ("Treasury - payment release", ["PAYMENT_RELEASE"]),
    "Z_VENDOR_ADMIN": ("Vendor master maintenance", ["VENDOR_CREATE", "VENDOR_CHANGE"]),
    "Z_GL_ACCT": ("General ledger accountant", ["JE_POST"]),
    "Z_IT_ADMIN": ("User administration", ["USER_ADMIN"]),
    "Z_DISPLAY": ("Display only", ["DISPLAY"]),
    "Z_FIREFIGHTER": ("Emergency access (firefighter ID)", ["PO_CREATE", "PO_APPROVE", "GRN_POST", "INVOICE_POST", "PAYMENT_RELEASE"]),
}
PO_LIMITS = {"Z_PURCH_LEAD": 100_000.0, "Z_PROC_MGR": 500_000.0, "Z_FIN_CTRL": 2_500_000.0, "Z_CFO": 1e12}

# (department, role, headcount)
STAFF = [
    ("Procurement", "Z_BUYER", 9),
    ("Procurement", "Z_PURCH_LEAD", 2),
    ("Procurement", "Z_PROC_MGR", 2),
    ("Finance", "Z_FIN_CTRL", 2),
    ("Finance", "Z_CFO", 1),
    ("Stores", "Z_STORES", 7),
    ("Finance", "Z_AP_CLERK", 6),
    ("Finance", "Z_TREASURY", 3),
    ("Finance", "Z_VENDOR_ADMIN", 2),
    ("Finance", "Z_GL_ACCT", 6),
    ("IT", "Z_IT_ADMIN", 2),
    ("Operations", "Z_DISPLAY", 28),
]


def is_workday(d: date) -> bool:
    return d.weekday() != 6 and d not in HOLIDAYS


def workdays(start: date, end: date) -> list[date]:
    out, d = [], start
    while d <= end:
        if is_workday(d):
            out.append(d)
        d += timedelta(days=1)
    return out


def next_workday(d: date) -> date:
    while not is_workday(d):
        d += timedelta(days=1)
    return d


def at(d: date, hours: float) -> datetime:
    return datetime(d.year, d.month, d.day) + timedelta(seconds=round(hours * 3600))


def office_time(rng: np.random.Generator, d: date, start: float = 9.5, end: float = 18.5) -> datetime:
    return at(d, float(rng.uniform(start, end)))


def make_pan(rng: np.random.Generator, holder: str, used: set[str]) -> str:
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    while True:
        pan = (
            "".join(rng.choice(list(letters), 3))
            + holder
            + str(rng.choice(list(letters)))
            + f"{int(rng.integers(0, 10000)):04d}"
            + str(rng.choice(list(letters)))
        )
        if pan not in used:
            used.add(pan)
            return pan


def make_bank(rng: np.random.Generator, used: set[str]) -> tuple[str, str]:
    while True:
        acct = str(int(rng.integers(10**10, 10**14)))
        if acct not in used:
            used.add(acct)
            bank = str(rng.choice(BANKS))
            ifsc = f"{bank}0{int(rng.integers(0, 10**6)):06d}"
            return acct, ifsc


def make_address(rng: np.random.Generator, state: str) -> str:
    cities, pin_prefix = STATES[state]
    city = str(rng.choice(cities))
    pin = pin_prefix + "".join(str(int(x)) for x in rng.integers(0, 10, 6 - len(pin_prefix)))
    return f"{int(rng.integers(1, 400))}, {rng.choice(STREETS)} Road, {rng.choice(AREAS)}, {city} - {pin}"


def gstin_for(state: str, pan: str) -> str:
    return make_gstin(state, pan)
