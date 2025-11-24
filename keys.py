import csv
import sys
import os
from datetime import datetime
import string
import random


def load_keys(filename="keys.csv"):
    """Load keys from CSV file"""
    if not os.path.exists(filename):
        with open(filename, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["key", "banned", "comment"])
    keys = {}
    with open(filename, "r", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            keys[row["key"]] = {
                "banned": int(row["banned"]),
                "comment": row.get("comment", ""),
            }
    return keys


def save_keys(keys, filename="keys.csv"):
    """Save keys to CSV file"""
    fieldnames = ["key", "banned", "comment"]
    with open(filename, "w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        for key, data in keys.items():
            writer.writerow(
                {
                    "key": key,
                    "banned": data["banned"],
                    "comment": data["comment"],
                }
            )


def generate_key():
    """Generate a random key with format similar to vAD144Q6XpYqxLgk9q"""
    letters_digits = string.ascii_letters + string.digits
    symbols = "*[]#+@"
    key = random.choice(letters_digits)
    all_chars = letters_digits + symbols
    key += "".join(random.choices(all_chars, k=15))
    key += random.choice(letters_digits)
    return key


def add_key(comment="Active user"):
    """Add a new key"""
    keys = load_keys()
    key = generate_key()
    if key in keys:
        print(f"Key '{key}' already exists")
        return
    keys[key] = {
        "banned": 0,
        "comment": comment,
    }
    save_keys(keys)
    print(f"Generated key: {key}")


def ban_key(key, reason="Banned"):
    """Ban an existing key"""
    keys = load_keys()
    if key not in keys:
        print(f"Key '{key}' not found")
        return

    keys[key]["banned"] = 1
    keys[key]["comment"] = reason
    save_keys(keys)
    print(f"Key '{key}' banned successfully")


def unban_key(key, comment="Active user"):
    """Unban an existing key"""
    keys = load_keys()
    if key not in keys:
        print(f"Key '{key}' not found")
        return
    keys[key]["banned"] = 0
    keys[key]["comment"] = comment
    save_keys(keys)
    print(f"Key '{key}' unbanned successfully")


def list_keys():
    """List all keys and their status"""
    keys = load_keys()
    if not keys:
        print("No keys found")
        return
    print(f"{'Key':<20} {'Status':<10} {'Comment':<30}")
    print("-" * 60)
    for key, data in keys.items():
        status = "banned" if data["banned"] else "active"
        print(f"{key:<20} {status:<10} {data['comment']:<30}")


def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python keys.py add [comment]")
        print("  python keys.py ban <key> [reason]")
        print("  python keys.py unban <key> [comment]")
        print("  python keys.py list")

    try:
        command = sys.argv[1].lower()
    except IndexError:
        command = None

    if command == "add":
        comment = sys.argv[2] if len(sys.argv) > 2 else "Active user"
        add_key(comment=comment)

    elif command == "ban":
        if len(sys.argv) < 3:
            print("Usage: python keys.py ban <key> [reason]")
            return
        reason = sys.argv[3] if len(sys.argv) > 3 else "Banned"
        ban_key(sys.argv[2], reason)

    elif command == "unban":
        if len(sys.argv) < 3:
            print("Usage: python keys.py unban <key> [comment]")
            return
        comment = sys.argv[3] if len(sys.argv) > 3 else "Active user"
        unban_key(sys.argv[2], comment)

    elif command == "list":
        list_keys()

    else:
        print(f"Unknown command: {command}")
        print("Available commands: add, ban, unban, list")


if __name__ == "__main__":
    main()
