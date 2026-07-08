from pydantic import BaseModel, Field, EmailStr, HttpUrl, SecretStr
from pydantic import field_validator, ValidationError, model_validator, ValidationInfo
from pydantic import computed_field, ConfigDict
from uuid import UUID, uuid4
from datetime import datetime, UTC
from typing import Literal, Annotated
class User(BaseModel):

    model_config = ConfigDict(populate_by_name=True, 
                              strict=True,
                              extra="allow",
                              validate_assignment=True) # accept both field name and alias when populate data



    username: Annotated[str, Field(min_length=3, max_length=20)]
    email: EmailStr
    uid: UUID = Field(alias="id", default_factory=uuid4)
    age: Annotated[int, Field(ge=13, le=130)]
    website: HttpUrl | None = None
    password : SecretStr
    verified_at: datetime | None = None
    bio: str = "" # default values
    is_active: bool = True
    first_name: str = ""
    last_name: str = ""
    follower_count: int = 0

    @field_validator("username") #pass the name of the field
    @classmethod
    def validate_username(cls, v: str) -> str:
        if not v.replace("_", "").isalnum():
            raise ValueError("Username must be alphanumeric (underscores allowed)")
        return v.lower()
    # URL validator that adds https before an url
    @field_validator("website", mode="before")
    @classmethod
    def validate_url(cls, url: str | None) -> str | None:
        if url and not url.startswith(("http://", "https://")):
            return f"https://{url}"
        return url
    
    @computed_field
    @property
    def display_name(self) -> str:
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username
    @computed_field
    @property
    def is_influencer(self) -> bool:
        return self.follower_count > 10000


# user = User(...)
# user.model_dump()
# user.model_dump_json()
from functools import partial


class Comment(BaseModel):
    content: str
    author_email: EmailStr
    likes: int = 0


class BlogPost(BaseModel):
    title: Annotated[str, Field(min_length=3, max_length=200)]
    content: Annotated[str, Field(min_length=10, max_length=200)]
    view_count: int = 0
    is_published: bool = False
    tags: list[str] = Field(default_factory=list)
    # created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    created_at: datetime = Field(default_factory=partial(datetime.now, tz=UTC))
    author: User
    status: Literal["draft", "published", "archived"] = "draft"
    slug : Annotated[str, Field(pattern=r"^[a-z0-9-]+$")]
    comments: list[Comment] = Field(default_factory=list)




# User that contains only alpha-numerical characters

class UserRegistration(BaseModel):
    email: EmailStr
    password: str
    confirm_password: str
    @model_validator(mode="after")
    def password_match(self) -> "UserRegistration":
        if self.password != self.confirm_password:
            raise ValueError("Passwords are not identical")
        return self
    
# try:
#     user_reg = UserRegistration("tuma@gmail.com", "secret124", "secret456")
# except ValidationError as e:
#     print(f"e")

# user = User(
#     username="Tuma_Bud",
#     email="tuma@gmail.com",
#     age=13,
#     password="Vivalatopa",
#     website="https://tuma.com",
#     first_name="Tuma",
#     last_name="Bud",
#     )

# print(user.model_dump_json(indent=2))

# post_data = {
#     "title": "Understanding tuma",
#     "content": "Pydantic make this intuitive",
#     "slug": "understandingpydantic",
#     "author": {
#         "username": "tuma",
#         "email": "tuma@gmai.com",
#         "age": 39,
#         "password": "dhfrovnwro"
#     },
#     "comments": [
#         {
#             "content": "Nested models",
#             "author_email": "jfnsdoj@gmail.com",
#             "likes": 25
#         },
#                 {
#             "content": "Nested models 2",
#             "author_email": "rgjnrf@gmail.com",
#             "likes": 100
#         },
#     ],
# }

# post = BlogPost(**post_data) # unpacking all the fields
# # post = BlogPost.model_validate(post_data) # equivalent to validate all fields
# print(post.model_dump_json(indent=2))


user_data = {
    "username": "Tuma_Bud",
    "id": "3bc4bf25-1b73-44da-9078-f2bb310c7374",
    "email": "tuma@gmail.com",
    "age": 13,
    "password": "Vivalatopa",
    "website": "https://tuma.com",
    "first_name": "Tuma",
    "last_name": "Bud",
    }
import json
user = User(**user_data)
# print(user.model_dump_json(indent=2, by_alias=True, exclude={"password"}))
print(user.model_dump_json(indent=2, by_alias=True, include={"username", "email"}))

user = User.model_validate_json(json.dumps(user_data))

print(user.model_dump_json(indent=2, by_alias=True, include={"username", "email"}))