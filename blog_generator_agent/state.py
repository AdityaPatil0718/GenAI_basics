from pydantic import BaseModel

class BlogState(BaseModel):
    #user
    topic: str= ""
    audience: str="General Reader"

    #Research
    research: str= ""
    research_feedback: str =""

    #Writer
    draft: str = ""
    draft_feedback: str = ""

    #editor
    final_blog:str =""

    #metadata
    revision_count: int = 0