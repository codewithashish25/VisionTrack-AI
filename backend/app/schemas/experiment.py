"""Public evaluation summaries for trained experiments."""

from pydantic import BaseModel, Field


class ClassMetrics(BaseModel):
    """Held-out precision, recall, and F1 for one class."""

    class_name: str
    precision: float = Field(ge=0, le=1)
    recall: float = Field(ge=0, le=1)
    f1: float = Field(ge=0, le=1)


class ExperimentInfo(BaseModel):
    """A compact model-card evaluation record safe for the UI."""

    experiment_id: str
    name: str
    model_id: str
    dataset: str
    evaluation_split: str
    test_images: int = Field(gt=0)
    map50: float = Field(ge=0, le=1)
    map50_95: float = Field(ge=0, le=1)
    confidence: float = Field(ge=0, le=1)
    precision: float = Field(ge=0, le=1)
    recall: float = Field(ge=0, le=1)
    f1: float = Field(ge=0, le=1)
    per_class: list[ClassMetrics]
    known_limitations: list[str]


class ExperimentRegistry(BaseModel):
    """Evaluation records available to the application."""

    experiments: list[ExperimentInfo]
