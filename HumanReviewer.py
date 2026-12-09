from state import PostState
from langgraph.types import interrupt
class HumanReviewer:
    def human_review(self,state: PostState):
        human_response = interrupt({
            "message": "Do you satisfied with this post",
            "post": state['post']
        }
        )
        return {
            "feedback": human_response['feedback'],
            "approved": human_response['approved']
        }

    def check_approval(self,state: PostState):
        if state['approved']:
            return "approved"
        else:
            return "rejected"