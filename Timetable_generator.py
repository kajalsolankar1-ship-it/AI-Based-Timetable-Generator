import pandas as pd
import os

os.makedirs("output", exist_ok=True)

teachers = pd.read_csv("data/teachers.csv")
subjects = pd.read_csv("data/subjects.csv")
classrooms = pd.read_csv("data/classrooms.csv")

days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
periods_per_day = 6
MAX_LECTURES_PER_TEACHER_PER_DAY = 2

timetable = {day: [None] * periods_per_day for day in days}

teacher_schedule = set()          # (teacher, day, period)
room_schedule = set()             # (room, day, period)
daily_subjects = {day: set() for day in days}
teacher_daily_load = {day: {} for day in days}

for _, subject in subjects.iterrows():
    subject_name = subject["Name"]
    hours = subject["HoursPerWeek"]

    teacher = teachers[teachers["Subjects"] == subject_name]["TeacherID"].values[0]

    for _ in range(hours):
        placed = False

        for day in days:
            if subject_name in daily_subjects[day]:
                continue

            teacher_daily_load[day].setdefault(teacher, 0)
            if teacher_daily_load[day][teacher] >= MAX_LECTURES_PER_TEACHER_PER_DAY:
                continue

            for period in range(periods_per_day):
                if timetable[day][period] is not None:
                    continue

                if period > 0 and timetable[day][period - 1]:
                    if subject_name in timetable[day][period - 1]:
                        continue

                if (teacher, day, period) in teacher_schedule:
                    continue

                for room in classrooms["RoomID"]:
                    if (room, day, period) not in room_schedule:
                        timetable[day][period] = f"{subject_name} ({teacher}) - {room}"

                        teacher_schedule.add((teacher, day, period))
                        room_schedule.add((room, day, period))
                        daily_subjects[day].add(subject_name)
                        teacher_daily_load[day][teacher] += 1

                        placed = True
                        break

                if placed:
                    break
            if placed:
                break

        if not placed:
            print(f"⚠ Could not place {subject_name}")


df = pd.DataFrame(timetable).T
df.to_excel("output/timetable.xlsx")

print("✅ FINAL OPTIMIZED TIMETABLE GENERATED SUCCESSFULLY")
