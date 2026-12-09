from langchain_openai import ChatOpenAI
from state import PostState
from dotenv import load_dotenv
load_dotenv()
class PostGenerator:
    def __init__(self):
        self.llm=ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.7
        )

    def generate_post(self,state: PostState):

        if state["project_details"]:
            source_information = f"""
            Use the following actual project information:

            {state['project_details']}
            """
        else:
            source_information = """
            No repository information was provided.

            Generate the post using only the user's request.
            Do not invent technical implementation details,
            achievements, or project features.
            """

        prompt = f"""
        You are a professional social media content creator.

        User Request:
        {state['request']}

        Platform:
        {state['post_type']}

        Source Information:
        {source_information}

        Create an engaging and detailed post.
        Include a strong opening hook.
        Maintain the appropriate platform tone.

        Return only the generated post.
        """

        response = self.llm.invoke(prompt)

        return {
            "post": response.content
        }

    def revise_post(self,state: PostState):

        prompt = f"""
            Original post:
            {state['post']}

            Human feedback:
            {state['feedback']}

            Improve the post using the feedback.
            Return only the revised post .
            """

        response = self.llm.invoke(prompt)

        return {
            "post": response.content,
            "feedback": ""
        }