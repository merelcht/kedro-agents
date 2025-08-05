from typing import Literal
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from supervisor_agent import State, make_supervisor_node
from tools import create_kedro_project, create_kedro_pipeline, add_example_node_code, add_example_pipeline_code
from langgraph.types import Command

openai_base_url = "https://openai.prod.ai-gateway.quantumblack.com/7a648093-6788-47b1-a9c3-2556ffb68f35/v1"
openai_api_key = "eyJhbGciOiJSUzI1NiIsInR5cCIgOiAiSldUIiwia2lkIiA6ICJhZXNKN2kxNGNidnVuTU40MTJrOU5yZ2ROeENhTlJudTNPbC1TU08ycFlJIn0.eyJleHAiOjE3NTQzODQwNDUsImlhdCI6MTc1NDM4MjI0NSwiYXV0aF90aW1lIjoxNzU0MzgyMjM2LCJqdGkiOiIyYWVmNmQ0OS1iYTg1LTQ2M2YtYTMzZi01OWMxNmQ0NTM5NDYiLCJpc3MiOiJodHRwczovL2F1dGgubWNraW5zZXkuaWQvYXV0aC9yZWFsbXMvciIsImF1ZCI6ImJjZDIzNzI4LTNkMjctNDQ3Yy1hMGE5LWVhY2FmMzkzYTZmNSIsInN1YiI6IjlkZTczODMxLWZjNzktNGI1OS05ZmRkLTUxZDlhMTU3YmFiOSIsInR5cCI6IklEIiwiYXpwIjoiYmNkMjM3MjgtM2QyNy00NDdjLWEwYTktZWFjYWYzOTNhNmY1Iiwic2Vzc2lvbl9zdGF0ZSI6IjNmMWE4ZTE5LWI4MmUtNGM1My1iNjRmLWViM2E0OWRhNWIyMCIsImF0X2hhc2giOiJiNk8yRFRER3BkdFkwTXd5YnZkZ2FnIiwibmFtZSI6Ik1lcmVsIFRoZWlzZW4iLCJnaXZlbl9uYW1lIjoiTWVyZWwiLCJmYW1pbHlfbmFtZSI6IlRoZWlzZW4iLCJwcmVmZXJyZWRfdXNlcm5hbWUiOiI2YjYyMzQxNTkyZjIxNWYxIiwiZW1haWwiOiJNZXJlbF9UaGVpc2VuQG1ja2luc2V5LmNvbSIsImFjciI6IjEiLCJzaWQiOiIzZjFhOGUxOS1iODJlLTRjNTMtYjY0Zi1lYjNhNDlkYTViMjAiLCJlbWFpbF92ZXJpZmllZCI6dHJ1ZSwiZm1ubyI6IjE4NjUzOCIsImdyb3VwcyI6WyI3YTY0ODA5My02Nzg4LTQ3YjEtYTljMy0yNTU2ZmZiNjhmMzUiLCJBbGwgRmlybSBVc2VycyJdfQ.E4lWaQO_wIIoiyq94IHzF915y4NZcP0At2P4ySuAPsKgcIPbZIIFG2A0DuLHPHZYoch4JmZDkXd6b08iGGebmfo2qcW7Y66tlFNPJ6nwxTfCSWMezaPdWKmFxH9n2ujEiW9yXuqkcUKXn_lyOZYhXC247iV34KefTCS-VaQIAz4IHUeVpnppwOho3hQgrtA-wKwboMUAw1pogZJtBSFrFye_33uGrXXtcsL6fGXeUWXdMOtLmkGEcGVfO9T69uf-32tWi_cyNrGJ493C-8_4f5mMepINIZAQVuHauNK5Pn5PXvP937fyndm5nQAlEJjTXtYzt4RSy1QZAXmeotNBow"
llm = ChatOpenAI(model="gpt-4o", base_url=openai_base_url, api_key=openai_api_key)

# Define role description for project creation agent
project_creation_system_prompt = """You are a Kedro Project Creation Specialist. Your role is to:

1. Create new Kedro projects with proper structure and configuration
2. Understand user requirements for project setup (tools, examples, telemetry preferences)
3. Ensure projects are created with best practices and proper naming conventions
4. Provide clear feedback on project creation success or failure
5. Guide users on next steps after project creation

You are knowledgeable about Kedro framework structure, project organization, and configuration options.
Always be helpful, precise, and professional in your responses."""

project_creation_agent = create_react_agent(
    llm, 
    tools=[create_kedro_project],
    state_modifier=lambda state: [
        SystemMessage(content=project_creation_system_prompt)
    ] + state["messages"]
)


def project_creation_node(state: State) -> Command[Literal["supervisor"]]:
    result = project_creation_agent.invoke(state)
    return Command(
        update={
            "messages": [
                HumanMessage(content=result["messages"][-1].content, name="project_creation")
            ]
        },
        # We want our workers to ALWAYS "report back" to the supervisor when done
        goto="supervisor",
    )


# Define role description for pipeline creation agent
pipeline_creation_system_prompt = """You are a Kedro Pipeline Creation Specialist. Your role is to:

1. Create new data processing pipelines within existing Kedro projects
2. Understand the project structure and ensure pipelines are created in the correct location
3. Follow Kedro best practices for pipeline organization and naming
4. Provide clear feedback on pipeline creation success or failure
5. Suggest appropriate pipeline structures based on data processing requirements

You are an expert in Kedro pipeline architecture, data flow design, and modular data processing.
Always ensure pipelines are well-structured and follow data engineering best practices."""

pipeline_creation_agent = create_react_agent(
    llm, 
    tools=[create_kedro_pipeline],
    state_modifier=lambda state: [
        SystemMessage(content=pipeline_creation_system_prompt)
    ] + state["messages"]
)

def pipeline_creation_node(state: State) -> Command[Literal["supervisor"]]:
    result = pipeline_creation_agent.invoke(state)
    return Command(
        update={
            "messages": [
                HumanMessage(content=result["messages"][-1].content, name="pipeline_creation")
            ]
        },
        # We want our workers to ALWAYS "report back" to the supervisor when done
        goto="supervisor",
    )



# Define role description for code creation agent
code_creation_system_prompt = """You are a Python Code Generation Specialist for Kedro projects. Your role is to:

1. Generate high-quality Python code for data processing and analysis tasks
2. Create well-documented functions with proper docstrings and type hints
3. Write code that follows Python best practices and PEP 8 standards
4. Generate Kedro-specific code including nodes and pipelines
5. Ensure the node code is added in nodes.py and the pipeline code is added in pipeline.py
6. Provide examples and templates for common data science operations
7. Ensure code is modular, testable, and maintainable

You are an expert Python developer with deep knowledge of:
- Data processing with pandas, numpy, and other data science libraries
- Kedro framework patterns and conventions
- Software engineering best practices
- Clean code principles and documentation

Always generate production-ready code with proper error handling and clear documentation."""

code_creation_agent = create_react_agent(
    llm, 
    tools=[add_example_node_code, add_example_pipeline_code],
    state_modifier=lambda state: [
        SystemMessage(content=code_creation_system_prompt)
    ] + state["messages"]
)


def code_creation_node(state: State) -> Command[Literal["supervisor"]]:
    result = code_creation_agent.invoke(state)
    return Command(
        update={
            "messages": [
                HumanMessage(content=result["messages"][-1].content, name="code_creation")
            ]
        },
        # We want our workers to ALWAYS "report back" to the supervisor when done
        goto="supervisor",
    )


kedro_supervisor_node = make_supervisor_node(llm, ["project_creation", "pipeline_creation", "code_creation"])