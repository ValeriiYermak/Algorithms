

class Teacher:
    def __init__(self, first_name, last_name, age, email, can_teach_subjects):
        self.first_name = first_name
        self.last_name = last_name
        self.age = age
        self.email = email
        self.can_teach_subjects = set(can_teach_subjects)
        self.assigned_subjects = set()

    def __repr__(self):
        return f"{self.first_name} {self.last_name}"


def create_schedule(subjects, teachers):
    remaining_subjects = set(subjects)
    selected_teachers = []

    while remaining_subjects:
        best_teacher = None
        best_covered = set()

        for teacher in teachers:
            covered = teacher.can_teach_subjects & remaining_subjects
            if not covered:
                continue
            if (
                best_teacher is None
                or len(covered) > len(best_covered)
                or (
                    len(covered) == len(best_covered) and teacher.age < best_teacher.age
                )
            ):
                best_teacher = teacher
                best_covered = covered

        if best_teacher is None:
            return None

        best_teacher.assigned_subjects = best_covered
        selected_teachers.append(best_teacher)
        remaining_subjects -= best_covered
        teachers = [t for t in teachers if t != best_teacher]

    return selected_teachers


if __name__ == "__main__":
    subjects = {"Математика",
    "Фізика",
    "Хімія",
    "Інформатика",
    "Біологія"}
    teachers = [
        Teacher(
            "Олександр",
            "Іваненко",
            45,
            "o.ivanenko@example.com",
            {"Математика", "Фізика"},
        ),
        Teacher("Марія", "Петренко", 38, "m.petrenko@example.com", {"Хімія"}),
        Teacher(
            "Сергій",
            "Коваленко",
            50,
            "s.kovalenko@example.com",
            {"Інформатика", "Математика"},
        ),
        Teacher(
            "Наталія", "Шевченко", 29, "n.shevchenko@example.com", {"Біологія", "Хімія"}
        ),
        Teacher(
            "Дмитро",
            "Бондаренко",
            35,
            "d.bondarenko@example.com",
            {"Фізика", "Інформатика"},
        ),
        Teacher("Олена", "Гриценко", 42, "o.grytsenko@example.com", {"Біологія"}),
    ]
    schedule = create_schedule(subjects, teachers)
    if schedule:
        print("Розклад занять:\n")
        for teacher in schedule:
            print(f"{teacher.first_name} {teacher.last_name}, {teacher.age} років, email: {teacher.email}")
            print(f"Викладає предмети: {', '.join(teacher.assigned_subjects)}\n")
    else:
        print("Неможливо покрити всі предмети наявними викладачами.")
