from typing import TypedDict


class PostState(TypedDict):
    request:str
    post_type:str
    project_details:str
    links:list[str]
    post:str
    approved:bool
    feedback:str
    suggestions:str
