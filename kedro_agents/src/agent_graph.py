from langgraph.graph import StateGraph, MessagesState, START

from kedro_agents import kedro_supervisor_node, project_creation_node, pipeline_creation_node, code_creation_node
from supervisor_agent import State


def main():

    kedro_builder = StateGraph(State)
    kedro_builder.add_node("supervisor", kedro_supervisor_node)
    kedro_builder.add_node("project_creation", project_creation_node)
    kedro_builder.add_node("pipeline_creation", pipeline_creation_node)
    kedro_builder.add_node("code_creation", code_creation_node)

    kedro_builder.add_edge(START, "supervisor")
    kedro_graph = kedro_builder.compile()

    for s in kedro_graph.stream(
        {
            "messages": [
                ("user", "Can you create a new Kedro project called 'magic' and inside it create a new pipeline called 'my_pipeline'? Also add example code to the pipeline called 'my_pipeline. I want the example code to be a simple data processing pipeline with some actual functionality.'")
            ],
        },
        {"recursion_limit": 150},
    ):
        print(s)
        print("---")

if __name__ == "__main__":
    main()

