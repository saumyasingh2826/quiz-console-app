from question_service import QuestionService


def main():
    quiz = QuestionService()

    quiz.play_quiz()
    quiz.print_score()


if __name__ == "__main__":
    main()