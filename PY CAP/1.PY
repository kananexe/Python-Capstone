import csv
import os
from collections import defaultdict

DATA_FILE = "study_sessions.csv"

DAY_NAMES = {
    1: "Monday",
    2: "Tuesday",
    3: "Wednesday",
    4: "Thursday",
    5: "Friday",
    6: "Saturday",
    7: "Sunday",
}

SAMPLE_SESSIONS = [
    {"day": 1, "subject": "Python", "minutes": 45},
    {"day": 1, "subject": "Calculus", "minutes": 30},
    {"day": 2, "subject": "Algorithms", "minutes": 60},
    {"day": 2, "subject": "Python", "minutes": 40},
    {"day": 3, "subject": "Calculus", "minutes": 50},
    {"day": 3, "subject": "Algorithms", "minutes": 35},
    {"day": 4, "subject": "Python", "minutes": 75},
    {"day": 4, "subject": "Calculus", "minutes": 45},
    {"day": 5, "subject": "Algorithms", "minutes": 55},
    {"day": 5, "subject": "Python", "minutes": 50},
    {"day": 6, "subject": "Calculus", "minutes": 65},
]


def save_sessions(sessions, filename=DATA_FILE):
    with open(filename, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["day", "subject", "minutes"])
        writer.writeheader()
        writer.writerows(sessions)


def load_sessions(filename=DATA_FILE):
    if not os.path.exists(filename):
        save_sessions(SAMPLE_SESSIONS, filename)
        return [dict(row) for row in SAMPLE_SESSIONS]

    loaded = []
    with open(filename, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            try:
                day = int(row["day"])
                subject = row["subject"].strip()
                minutes = int(row["minutes"])
                if 1 <= day <= 7 and subject and minutes > 0:
                    loaded.append({"day": day, "subject": subject, "minutes": minutes})
            except (ValueError, KeyError, TypeError):
                continue

    if not loaded:
        save_sessions(SAMPLE_SESSIONS, filename)
        return [dict(row) for row in SAMPLE_SESSIONS]
    return loaded


def prompt_day():
    while True:
        raw = input("Enter day (1=Mon .. 7=Sun): ").strip()
        try:
            day = int(raw)
            if 1 <= day <= 7:
                return day
        except ValueError:
            pass
        print("Invalid day. Enter a whole number from 1 to 7.")


def prompt_subject():
    while True:
        subject = input("Enter subject name: ").strip()
        if subject:
            return subject
        print("Subject cannot be empty.")


def prompt_minutes():
    while True:
        raw = input("Enter minutes studied (positive whole number): ").strip()
        try:
            minutes = int(raw)
            if minutes > 0:
                return minutes
        except ValueError:
            pass
        print("Invalid minutes. Enter a positive whole number greater than 0.")


def add_session(sessions):
    print("\n--- Add Study Session ---")
    print("Tip: You can also enter comma-separated format like 1,Python,45 or press Enter for prompts.")
    quick = input("Quick entry (day,subject,minutes) or Enter: ").strip()

    if quick:
        parts = [p.strip() for p in quick.split(",")]
        if len(parts) == 3:
            try:
                day = int(parts[0])
                subject = parts[1]
                minutes = int(parts[2])
                if 1 <= day <= 7 and subject and minutes > 0:
                    sessions.append({"day": day, "subject": subject, "minutes": minutes})
                    save_sessions(sessions)
                    print(f"Saved: {day},{subject},{minutes} ({DAY_NAMES[day]})")
                    return
            except ValueError:
                pass
        print("Quick entry invalid; switching to guided prompts.")

    day = prompt_day()
    subject = prompt_subject()
    minutes = prompt_minutes()
    sessions.append({"day": day, "subject": subject, "minutes": minutes})
    save_sessions(sessions)
    print(f"Saved: {day},{subject},{minutes} ({DAY_NAMES[day]})")


def view_sessions(sessions):
    print("\n--- Saved Study Sessions ---")
    if not sessions:
        print("No study sessions recorded yet.")
        return

    print(f"{'#':<4} {'Day':<13} {'Subject':<18} {'Minutes':<8} {'CSV Format'}")
    print("-" * 58)
    for idx, s in enumerate(sessions, start=1):
        day_label = f"{s['day']} ({DAY_NAMES[s['day']][:3]})"
        csv_line = f"{s['day']},{s['subject']},{s['minutes']}"
        print(f"{idx:<4} {day_label:<13} {s['subject']:<18} {s['minutes']:<8} {csv_line}")


def show_summary(sessions):
    print("\n--- Weekly Study Summary ---")
    if not sessions:
        print("No study sessions recorded yet.")
        return

    total_minutes = sum(s["minutes"] for s in sessions)
    avg_session = total_minutes / len(sessions)
    hours = total_minutes // 60
    rem_mins = total_minutes % 60

    by_subject = defaultdict(int)
    by_day = defaultdict(int)
    for s in sessions:
        by_subject[s["subject"]] += s["minutes"]
        by_day[s["day"]] += s["minutes"]

    print(f"Total sessions : {len(sessions)}")
    print(f"Total time     : {total_minutes} mins ({hours}h {rem_mins}m)")
    print(f"Avg / session  : {avg_session:.1f} mins")

    print("\nBy Subject:")
    for subj, mins in sorted(by_subject.items(), key=lambda x: x[1], reverse=True):
        pct = (mins / total_minutes) * 100
        print(f"  - {subj:<16}: {mins:>4} mins ({pct:.1f}%)")

    print("\nBy Day (1=Mon .. 7=Sun):")
    for d in range(1, 8):
        mins = by_day[d]
        print(f"  - {d} ({DAY_NAMES[d]:<9}): {mins:>4} mins")


def print_text_fallback_chart(sessions):
    by_subject = defaultdict(int)
    for s in sessions:
        by_subject[s["subject"]] += s["minutes"]

    max_val = max(by_subject.values()) if by_subject else 1
    print("\n[Text Chart Fallback - Minutes by Subject]")
    for subj, mins in sorted(by_subject.items(), key=lambda x: x[1], reverse=True):
        bar_len = int((mins / max_val) * 30)
        print(f"{subj:<15} | {'#' * bar_len} {mins}m")


def display_charts(sessions):
    print("\n--- Study Charts ---")
    if not sessions:
        print("No study sessions recorded yet.")
        return

    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib is not installed. Run: pip install matplotlib")
        print_text_fallback_chart(sessions)
        return

    by_day = [sum(s["minutes"] for s in sessions if s["day"] == d) for d in range(1, 8)]
    day_labels = [f"{d}-{DAY_NAMES[d][:3]}" for d in range(1, 8)]

    by_subject = defaultdict(int)
    for s in sessions:
        by_subject[s["subject"]] += s["minutes"]

    subjects = list(by_subject.keys())
    subject_mins = [by_subject[k] for k in subjects]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))

    ax1.bar(day_labels, by_day)
    ax1.set_title("Minutes Studied by Day")
    ax1.set_xlabel("Day of Week (1=Mon)")
    ax1.set_ylabel("Minutes")

    ax2.bar(subjects, subject_mins)
    ax2.set_title("Minutes Studied by Subject")
    ax2.set_xlabel("Subject")
    ax2.set_ylabel("Minutes")

    plt.tight_layout()
    plt.show()


def main():
    sessions = load_sessions()
    while True:
        print("\n=== Student Weekly Study Tracker ===")
        print("1. Add a session")
        print("2. View saved sessions")
        print("3. Show a summary")
        print("4. Display charts")
        print("5. Exit")

        choice = input("Select an option (1-5): ").strip()
        if choice == "1":
            add_session(sessions)
        elif choice == "2":
            view_sessions(sessions)
        elif choice == "3":
            show_summary(sessions)
        elif choice == "4":
            display_charts(sessions)
        elif choice == "5":
            save_sessions(sessions)
            print("Progress saved. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 5.")


if __name__ == "__main__":
    main()