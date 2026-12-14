from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Question:
    question_id: int
    question: str
    options: tuple[str, ...]
    answer: str

    def __post_init__(self):
        if len(self.options) != 4:
            raise ValueError("A question must have exactly 4 options.")

        if self.answer not in self.options:
            raise ValueError("Correct answer must be one of the options.")