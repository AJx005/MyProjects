def get_mark(component_name):
    while True:
        mark = float(input(f"Enter {component_name} mark (0-100): "))
        if 0 <= mark <= 100:
            return mark
        else:
            print("Error: Mark must be between 0 and 100. Try again.")

def letter_grade(score):
    if score >= 90:
        return "A"
    elif score >= 80:
        return "B"
    elif score >= 70:
        return "C"
    elif score >= 60:
        return "D"
    else:
        return "F"

def print_report(name, quiz, assignment, midterm, final, total, grade):
    print("\n----- Student Grade Report -----")
    print("Name:", name)
    print("Quiz:", quiz)
    print("Assignment:", assignment)
    print("Midterm:", midterm)
    print("Final:", final)
    print("Total Score:", round(total, 2))
    print("Letter Grade:", grade)
    print("--------------------------------")

student_name = input("Enter student name: ")

quiz = get_mark("Quiz")
assignment = get_mark("Assignment")
midterm = get_mark("Midterm")
final = get_mark("Final")

total_score = (quiz * 0.10) + (assignment * 0.20) + (midterm * 0.30) + (final * 0.40)

grade = letter_grade(total_score)

print_report(student_name, quiz, assignment, midterm, final, total_score, grade)