from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, SecretStr, StringConstraints

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
RecordId = Annotated[int, Field(ge=1, le=2**31 - 1)]
Password = Annotated[SecretStr, Field(min_length=8, max_length=128)]
TaskStatus = Literal["todo", "in_progress", "done"]


class InputSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ResponseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class UserUpdateSchema(InputSchema):
    name: Name
    email: Annotated[EmailStr, Field(max_length=254)]
    password: Password | None = None


class UserCreateSchema(UserUpdateSchema):
    password: Password


class UserResponseSchema(ResponseSchema):
    id: int
    name: str
    email: EmailStr


class ProjectUpdateSchema(InputSchema):
    title: Title
    description: str | None = None
    owner_id: RecordId


class ProjectCreateSchema(ProjectUpdateSchema):
    pass


class ProjectResponseSchema(ResponseSchema):
    id: int
    title: str
    description: str | None
    owner_id: int


class TaskUpdateSchema(InputSchema):
    title: Title
    description: str | None = None
    status: TaskStatus = "todo"
    project_id: RecordId
    assignee_ids: list[RecordId] = Field(default_factory=list, max_length=100)


class TaskCreateSchema(TaskUpdateSchema):
    pass


class TaskResponseSchema(ResponseSchema):
    id: int
    title: str
    description: str | None
    status: TaskStatus
    project_id: int
    assignees: list[UserResponseSchema]
