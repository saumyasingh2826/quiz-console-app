from question import Question


class QuestionService:

    def __init__(self):
        self.questions = [
            Question(
                1, "What is the size of int?",
                ("2", "4", "6", "8"), "4"
            ),
            Question(
                2, "What is the size of double?",
                ("2", "4", "6", "8"), "8"
            ),
            Question(
                3, "What is the size of char?",
                ("2", "4", "6", "8"), "2"
            ),
            Question(
                4, "What is the size of float?",
                ("2", "4", "6", "8"), "4"
            ),
            Question(
                5, "What is the size of long?",
                ("2", "4", "6", "8"), "8"
            )
        ]

        self.user_answers = []

    def play_quiz(self):

        print("\n==========  QUIZ ==========\n")

        for question in self.questions:

            print(f"\nQuestion {question.question_id}: "
                  f"{question.question}")

            for index, option in enumerate(question.options, start=1):
                print(f"{index}. {option}")

            while True:
                try:
                    choice = int(input("Enter your answer (1-4): "))

                    if 1 <= choice <= len(question.options):
                        selected_answer = question.options[choice - 1]
                        self.user_answers.append(selected_answer)
                        break

                    print("Please enter a number between 1 and 4.")

                except ValueError:
                    print("Invalid input! Please enter a number.")

    def calculate_score(self):

        return sum(
            answer == question.answer
            for question, answer in zip(
                self.questions, self.user_answers
            )
        )

    def print_score(self):

        score = self.calculate_score()
        total = len(self.questions)
        percentage = (score / total) * 100

        print("\n========== QUIZ RESULT ==========")
        print(f"Total Questions : {total}")
        print(f"Correct Answers : {score}")
        print(f"Wrong Answers   : {total - score}")
        print(f"Final Score     : {score}/{total}")
        print(f"Percentage      : {percentage:.2f}%")

        if percentage == 100:
            print("Excellent! Perfect Score!")

        elif percentage >= 60:
            print("Great Job! Keep Practicing.")

        else:
            print("Keep Learning and Try Again!")

        print("================================")