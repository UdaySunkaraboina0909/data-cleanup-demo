"""Generate a messy customer CSV for the demo. All names and contacts are made up."""
import csv
import random
import sys

FIRST = ["asha", "Ravi", "MEERA", "john", "Fatima", "li", "Carlos", "Priya", "Tom", "Sana"]
LAST = ["Rao", "SHARMA", "smith", "Khan", "Wei", "Diaz", "Nair", "Brown", "Iyer", "Ali"]
CITIES = ["Hyderabad", "hyderabad ", "HYDERABAD", "Mumbai", " mumbai", "Pune", "pune", "Delhi", "New Delhi"]
DATE_FORMATS = ["{d:02d}/{m:02d}/{y}", "{y}-{m:02d}-{d:02d}", "{d}-{m}-{y}", "{d:02d}.{m:02d}.{y}"]


def build(n: int = 300, seed: int = 11):
    rng = random.Random(seed)
    rows = []
    for i in range(n):
        first, last = rng.choice(FIRST), rng.choice(LAST)
        digits = "".join(str(rng.randint(0, 9)) for _ in range(9))
        phone = rng.choice(["+91 9{}", "09{}", "9{}", "91-9{}"]).format(digits)
        if rng.random() < 0.05:
            phone = phone[:-3]
        email = f"{first}.{last}{i % 40}@example.com"
        email = rng.choice([email, email.upper(), " " + email + " ", email.replace("@", " @ ")])
        if rng.random() < 0.04:
            email = email.replace("@", "")
        d, m, y = rng.randint(1, 28), rng.randint(1, 12), rng.choice([2024, 2025, 2026])
        amount = rng.choice(["{:.2f}", "Rs. {:,.2f}", "{:,.0f}", " {:.2f} "]).format(rng.uniform(200, 90000))
        rows.append([rng.choice([first, "  " + first, first + "  "]) + " " + last, email, phone,
                     rng.choice(CITIES), rng.choice(DATE_FORMATS).format(d=d, m=m, y=y), amount])
    for _ in range(n // 10):            # exact and near duplicates
        rows.append(list(rng.choice(rows)))
    for _ in range(5):
        rows.append(["", "", "", "", "", ""])
    rng.shuffle(rows)
    return rows


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "messy_customers.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Customer Name", "E-mail", "Phone No", "City", "Order Date", "Amount"])
        w.writerows(build())
    print("wrote", path)
