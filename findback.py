"""
FindBack: Smart Lost and Found Management System
Course: Computational Thinking and Programming (2026CSAE100)

Features:
  1. Report a lost item
  2. Report a found item
  3. Search items
  4. Find potential matches (rule-based scoring and ranking)
  5. Mark an item pair as recovered
  6. View statistics
  7. Exit

Data is stored in two CSV files in the same folder as this program:
  lost_items.csv and found_items.csv
"""

import csv
import os
from datetime import datetime


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOST_FILE = os.path.join(BASE_DIR, "lost_items.csv")
FOUND_FILE = os.path.join(BASE_DIR, "found_items.csv")

FIELDS = ["id", "name", "category", "colour", "description",
          "location", "date", "status"]

CATEGORIES = ["Wallet", "ID Card", "Electronics", "Books",
              "Keys", "Bag", "Clothing", "Other"]


STOP_WORDS = {"a", "an", "the", "is", "of", "with", "and", "in", "on",
              "at", "my", "has", "have", "it", "to", "for", "near"}


POINTS_CATEGORY = 30
POINTS_NAME = 25
POINTS_COLOUR = 15
POINTS_LOCATION = 15
POINTS_DESCRIPTION = 10
POINTS_DATE = 5

MIN_SCORE = 30
MAX_RESULTS = 5


def load_records(filename):
    """Read all records from a CSV file and return them as a list of dicts."""
    if not os.path.exists(filename):
        return []
    try:
        with open(filename, "r", newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))
    except (OSError, csv.Error) as error:
        print(f"Could not read {filename}: {error}")
        return []


def save_records(filename, records):
    """Write the list of dicts back to the CSV file."""
    try:
        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(records)
        return True
    except OSError as error:
        print(f"Could not save {filename}: {error}")
        return False


def next_id(records, prefix):
    """Create the next ID such as L001 or F004."""
    highest = 0
    for record in records:
        number_part = record["id"][1:]
        if number_part.isdigit():
            highest = max(highest, int(number_part))
    return f"{prefix}{highest + 1:03d}"


def get_text(prompt, required=True):
    """Ask for text. If required, keep asking until something is typed."""
    while True:
        value = input(prompt).strip()
        if value or not required:
            return value
        print("This field cannot be empty. Please try again.")


def get_date(prompt):
    """Ask for a date in YYYY-MM-DD format. Blank means today."""
    while True:
        value = input(prompt).strip()
        if value == "":
            return datetime.today().strftime("%Y-%m-%d")
        try:
            parsed = datetime.strptime(value, "%Y-%m-%d")
        except ValueError:
            print("Invalid date. Use the format YYYY-MM-DD (e.g. 2026-11-20).")
            continue
        if parsed > datetime.today():
            print("The date cannot be in the future.")
            continue
        return value


def get_choice(prompt, low, high):
    """Ask for a whole number between low and high (inclusive)."""
    while True:
        value = input(prompt).strip()
        try:
            number = int(value)
        except ValueError:
            print("Please enter a number.")
            continue
        if low <= number <= high:
            return number
        print(f"Please enter a number between {low} and {high}.")


def choose_category():
    """Show the category list and return the chosen category."""
    print("Categories:")
    for index, category in enumerate(CATEGORIES, start=1):
        print(f"  {index}. {category}")
    choice = get_choice("Choose a category number: ", 1, len(CATEGORIES))
    return CATEGORIES[choice - 1]


def show_record(record):
    """Print one record in a readable format."""
    print(f"  [{record['id']}] {record['name']} ({record['category']}) "
          f"| Colour: {record['colour']} | Location: {record['location']} "
          f"| Date: {record['date']} | Status: {record['status']}")
    print(f"       Description: {record['description']}")


def report_item(kind):
    """Report a 'lost' or 'found' item and save it to the right CSV file."""
    filename = LOST_FILE if kind == "lost" else FOUND_FILE
    prefix = "L" if kind == "lost" else "F"
    records = load_records(filename)

    print(f"\n--- Report a {kind} item ---")
    record = {
        "id": next_id(records, prefix),
        "name": get_text("Item name (e.g. wallet): "),
        "category": choose_category(),
        "colour": get_text("Colour: ").lower(),
        "description": get_text("Short description: "),
        "location": get_text("Location (e.g. library): "),
        "date": get_date(f"Date {kind} (YYYY-MM-DD, blank = today): "),
        "status": "Open",
    }
    records.append(record)
    if save_records(filename, records):
        print(f"Saved successfully. Your {kind} item ID is {record['id']}.")


def search_items():
    """Search lost and/or found records by keyword."""
    print("\n--- Search items ---")
    print("1. Lost items\n2. Found items\n3. Both")
    choice = get_choice("Search in: ", 1, 3)
    keyword = get_text("Keyword (name, colour, location, etc.): ").lower()

    records = []
    if choice in (1, 3):
        records += load_records(LOST_FILE)
    if choice in (2, 3):
        records += load_records(FOUND_FILE)

    results = []
    for record in records:

        searchable = " ".join(record.values()).lower()
        if keyword in searchable:
            results.append(record)

    if not results:
        print("No matching records found.")
        return
    print(f"\n{len(results)} record(s) found:")
    for record in results:
        show_record(record)


def meaningful_words(text):
    """Return a set of useful lowercase words from a piece of text."""
    words = set()
    for word in text.lower().replace(",", " ").split():
        if word not in STOP_WORDS:
            words.add(word)
    return words


def calculate_score(lost, found):
    """
    Compare a lost record with a found record.
    Returns (score out of 100, list of reasons).
    """
    score = 0
    reasons = []


    if lost["category"] == found["category"]:
        score += POINTS_CATEGORY
        reasons.append("same category")


    lost_name = lost["name"].lower()
    found_name = found["name"].lower()
    if lost_name == found_name:
        score += POINTS_NAME
        reasons.append("same item name")
    elif meaningful_words(lost_name) & meaningful_words(found_name):
        score += POINTS_NAME // 2
        reasons.append("similar item name")


    if lost["colour"] == found["colour"]:
        score += POINTS_COLOUR
        reasons.append("same colour")


    lost_loc = lost["location"].lower()
    found_loc = found["location"].lower()
    if lost_loc == found_loc:
        score += POINTS_LOCATION
        reasons.append("same location")
    elif lost_loc in found_loc or found_loc in lost_loc:
        score += POINTS_LOCATION // 2
        reasons.append("similar location")


    common = (meaningful_words(lost["description"])
              & meaningful_words(found["description"]))
    if common:
        description_points = min(POINTS_DESCRIPTION, len(common) * 3)
        score += description_points
        reasons.append("common words: " + ", ".join(sorted(common)))


    try:
        lost_date = datetime.strptime(lost["date"], "%Y-%m-%d")
        found_date = datetime.strptime(found["date"], "%Y-%m-%d")
        gap = (found_date - lost_date).days
        if gap < 0:
            score -= 10
            reasons.append("found before it was lost (penalty)")
        elif gap <= 3:
            score += POINTS_DATE
            reasons.append("dates are very close")
        elif gap <= 14:
            score += POINTS_DATE // 2
            reasons.append("dates are fairly close")
    except ValueError:
        pass

    return max(score, 0), reasons


def find_matches():
    """Pick a lost item and show the best-matching found items."""
    print("\n--- Find potential matches ---")
    lost_records = [r for r in load_records(LOST_FILE) if r["status"] == "Open"]
    found_records = [r for r in load_records(FOUND_FILE) if r["status"] == "Open"]

    if not lost_records:
        print("There are no open lost-item reports.")
        return
    if not found_records:
        print("There are no open found-item reports to compare with.")
        return

    print("Open lost items:")
    for record in lost_records:
        show_record(record)

    lost_id = get_text("\nEnter the lost item ID (e.g. L001): ").upper()
    selected = None
    for record in lost_records:
        if record["id"] == lost_id:
            selected = record
            break
    if selected is None:
        print("No open lost item with that ID.")
        return


    scored = []
    for found in found_records:
        score, reasons = calculate_score(selected, found)
        if score >= MIN_SCORE:
            scored.append((score, found, reasons))
    scored.sort(key=lambda entry: entry[0], reverse=True)

    if not scored:
        print("No potential matches found yet. Check again later.")
        return

    print(f"\nTop matches for {selected['id']} ({selected['name']}):")
    for rank, (score, found, reasons) in enumerate(scored[:MAX_RESULTS], 1):
        print(f"\n#{rank}  Match score: {score}/100")
        show_record(found)
        print("       Why: " + "; ".join(reasons))


def mark_recovered():
    """Mark a lost item and its found item as recovered."""
    print("\n--- Mark items as recovered ---")
    lost_records = load_records(LOST_FILE)
    found_records = load_records(FOUND_FILE)

    lost_id = get_text("Lost item ID (e.g. L001): ").upper()
    found_id = get_text("Found item ID (e.g. F001): ").upper()

    lost_item = next((r for r in lost_records if r["id"] == lost_id), None)
    found_item = next((r for r in found_records if r["id"] == found_id), None)

    if lost_item is None or found_item is None:
        print("One or both IDs were not found.")
        return
    if lost_item["status"] == "Recovered" or found_item["status"] == "Recovered":
        print("One of these items is already marked as recovered.")
        return

    lost_item["status"] = "Recovered"
    found_item["status"] = "Recovered"
    if save_records(LOST_FILE, lost_records) and \
            save_records(FOUND_FILE, found_records):
        print(f"{lost_id} and {found_id} are now marked as recovered.")


def count_by(records, field):
    """Count how many records have each value of a field (dict)."""
    counts = {}
    for record in records:
        value = record[field]
        counts[value] = counts.get(value, 0) + 1
    return counts


def show_statistics():
    """Display summary statistics for all records."""
    print("\n--- Statistics ---")
    lost_records = load_records(LOST_FILE)
    found_records = load_records(FOUND_FILE)

    total_lost = len(lost_records)
    total_found = len(found_records)
    recovered = sum(1 for r in lost_records if r["status"] == "Recovered")

    print(f"Total lost reports  : {total_lost}")
    print(f"Total found reports : {total_found}")
    print(f"Items recovered     : {recovered}")
    if total_lost > 0:
        print(f"Recovery rate       : {recovered / total_lost * 100:.1f}%")

    if total_lost > 0:
        print("\nLost items by category:")
        counts = count_by(lost_records, "category")
        for category, number in sorted(counts.items(), key=lambda x: x[1],
                                       reverse=True):
            print(f"  {category:<12} {'#' * number} ({number})")

        locations = count_by(lost_records, "location")
        top_location = max(locations, key=locations.get)
        print(f"\nMost common place for losing items: {top_location} "
              f"({locations[top_location]} report(s))")
    else:
        print("\nNo lost-item data available yet.")


def show_menu():
    print("\n==============================")
    print("   FindBack: Lost & Found")
    print("==============================")
    print("1. Report a lost item")
    print("2. Report a found item")
    print("3. Search items")
    print("4. Find potential matches")
    print("5. Mark items as recovered")
    print("6. View statistics")
    print("7. Exit")


def main():
    while True:
        show_menu()
        choice = get_choice("Enter your choice (1-7): ", 1, 7)
        if choice == 1:
            report_item("lost")
        elif choice == 2:
            report_item("found")
        elif choice == 3:
            search_items()
        elif choice == 4:
            find_matches()
        elif choice == 5:
            mark_recovered()
        elif choice == 6:
            show_statistics()
        else:
            print("Thank you for using FindBack. Goodbye!")
            break


if __name__ == "__main__":
    main()
