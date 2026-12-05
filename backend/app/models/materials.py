from pydantic import BaseModel, Field

class Question(BaseModel):
    question: str
    choices: list[str] = Field(min_length=4, max_length=4) # Need to have ample amount of choices
    correct_index: int
    explanation: str
    source_excerpt: str

class Materials(BaseModel):
    summary: str
    study_guide: str
    quiz: list[Question]