from post_generator import PostGenerator
from HumanReviewer import HumanReviewer
from GitHubReader import GitHubReader
from langgraph.graph import StateGraph,START,END
from langgraph.types import Command
from state import PostState
from langgraph.checkpoint.memory import InMemorySaver

class Content_Creater_Assistant:
    def __init__(self):
        self.generator=PostGenerator()
        self.reviewer=HumanReviewer()
        self.reader=GitHubReader()
        self.app=self._build_graph()

    def _build_graph(self):
        graph = StateGraph(PostState)
        graph.add_node("fetch_project_details", self.reader.fetch_project_node)
        graph.add_node("generate_post", self.generator.generate_post)
        graph.add_node("revise", self.generator.revise_post)
        graph.add_node("review", self.reviewer.human_review)

        graph.add_edge(START, "fetch_project_details")
        graph.add_edge("fetch_project_details", "generate_post")
        graph.add_edge("generate_post", "review")
        graph.add_conditional_edges("review", self.reviewer.check_approval, {
            "approved": END,
            "rejected": "revise"
        })
        graph.add_edge("revise","review")
        memory = InMemorySaver()
        app = graph.compile(
            checkpointer=memory
        )
        return app

    def create(self,initial_state):

        CONFIG = {
            "configurable": {
                "thread_id": "post134"
            }
        }

        result = self.app.invoke(
            initial_state,
            config=CONFIG
        )

        while "__interrupt__" in result:

            interrupt_data = result["__interrupt__"][0].value

            print("\n========== REVIEW Post ==========")
            print(interrupt_data["post"])
            print("==================================")

            decision = input(
                "\nApprove this post? (yes/no): "
            ).strip().lower()

            if decision == "yes":

                human_input = {
                    "approved": True,
                    "feedback": ""
                }

            elif decision == "no":

                feedback = input(
                    "What changes should be made? "
                )

                human_input = {
                    "approved": False,
                    "feedback": feedback
                }

            else:
                print("Enter yes or no.")
                continue

            result = self.app.invoke(
                Command(resume=human_input),
                config=CONFIG
            )

        print("=========FINAL RESULT ==========")
        print("Approved Post:")
        print(result["post"])


creator=Content_Creater_Assistant()
# initial_state = {
#     "request": """
#     I recently started learning Docker.
#     I learned how Docker containers package an application
#     with its dependencies, how Docker images work, and how
#     Docker Compose helps run multiple services together.
#     Explain my learning experience in a simple and engaging way.
#     Make beginners feel motivated to learn Docker.
#     """,
#     "post_type": "Instagram",
#     "links": [],
#     "post": "",
#     "approved": False,
#     "feedback": ""
# }
initial_state= {
    "request": "I completed my Self-Correcting AI Coding Agent project using LangGraph. I want to share what I learned and the challenges I faced.",
    "post_type": "LinkedIn",
    "links": [
        "https://github.com/raviteja-98986/Coding_Agent"
    ],
    "post":"",
    "approved": False,
    "feedback": "",
    "suggestions": "once go through the github link and generate the post based on the features in the code"
}
creator.create(initial_state)


