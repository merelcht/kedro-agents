
import os
import subprocess
from langchain_core.tools import tool
import logging

logger = logging.getLogger(__name__)

@tool  
def create_kedro_project(
    project_name: str, tools: str = "none", example: str = "n", telemetry: str = "n"
) -> str:
    """Create a new Kedro project via kedro new command."""
    cmd = [
        "kedro", "new",
        "--name", project_name,
        "--tools", tools,
        "--example", example,
        "--telemetry", telemetry,
    ]

    logger.info("Creating Kedro project", project_name=project_name)

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=os.getcwd())

        if result.returncode == 0:
            logger.info("Project created successfully")
            return f"Kedro project '{project_name}' created successfully.\n\n{result.stdout}"
        else:
            return f"Failed to create project '{project_name}': {result.stderr or result.stdout}"
    except Exception as e:
        logger.error("Project creation failed", error=str(e))
        return f"Error creating Kedro project: {str(e)}"

@tool
def create_kedro_pipeline(project_name: str, pipeline_name: str) -> str:
    """Create a new Kedro pipeline inside the specified project."""
    logger.info("Creating Kedro pipeline", pipeline_name=pipeline_name)

    project_path = os.path.join(os.getcwd(), project_name)
    if not os.path.exists(project_path):
        return f"Error: Project folder '{project_path}' does not exist."

    cmd = ["kedro", "pipeline", "create", pipeline_name]

    try:
        result = subprocess.run(
            cmd,
            cwd=project_path,
            capture_output=True,
            text=True,
        )

        if result.returncode == 0:
            logger.info("Pipeline created successfully")
            return f"Pipeline '{pipeline_name}' created successfully in '{project_name}'.\n\n{result.stdout}"
        else:
            return f"Pipeline creation failed:\n\n{result.stderr or result.stdout}"

    except Exception as e:
        logger.error("Pipeline creation failed", error=str(e))
        return f"Error creating pipeline '{pipeline_name}': {str(e)}"
    

@tool
def add_example_node_code(project_name: str, pipeline_name: str, content: str) -> str:
    """Add example node code to the specified Kedro pipeline's nodes.py file.
    
    KEDRO NODE BEST PRACTICES:
    - Nodes should be pure functions with clear inputs and outputs
    - Always include type hints: def func(data: pd.DataFrame) -> pd.DataFrame:
    - Use descriptive docstrings following numpy/google style
    - Keep functions focused on a single responsibility
    - Example structure:
    
    ```python
    import pandas as pd
    from typing import Dict, Any
    
    def process_data(raw_data: pd.DataFrame, params: Dict[str, Any]) -> pd.DataFrame:
        \"\"\"Process raw data according to specified parameters.
        
        Args:
            raw_data: Input DataFrame to process
            params: Processing parameters from conf/
            
        Returns:
            Processed DataFrame ready for modeling
        \"\"\"
        # Implementation here
        return processed_data
    ```
    """
    logger.info("Adding example code to Kedro pipeline", pipeline_name=pipeline_name)
    
    project_path = os.path.join(os.getcwd(), project_name)
    if not os.path.exists(project_path):
        return f"Error: Project folder '{project_path}' does not exist."
    
    # Fix: Use proper path construction
    nodes_file_path = os.path.join(project_path, "src", project_name, "pipelines", pipeline_name, "nodes.py")
    
    try:
        # Ensure the directory exists
        os.makedirs(os.path.dirname(nodes_file_path), exist_ok=True)
        
        with open(nodes_file_path, "w") as file:
            file.write(content)
        
        return f"Example code successfully added to {pipeline_name}/nodes.py"
    except Exception as e:
        logger.error("Failed to add example code", error=str(e))
        return f"Error adding example code: {str(e)}"

@tool
def add_example_pipeline_code(project_name: str, pipeline_name: str, content: str) -> str:
    """Add example pipeline code to the specified Kedro pipeline's pipeline.py file.
    
    KEDRO PIPELINE BEST PRACTICES:
    - Import Pipeline and node from kedro.pipeline
    - Import your node functions from .nodes
    - Use descriptive node names for better visualization
    - Structure inputs/outputs to match your data catalog
    - Example structure:
    
    ```python
    from kedro.pipeline import Pipeline, node
    from .nodes import process_data, train_model, evaluate_model
    
    def create_pipeline(**kwargs) -> Pipeline:
        return Pipeline([
            node(
                func=process_data,
                inputs=["raw_data", "params:preprocessing"],
                outputs="processed_data",
                name="data_processing_node",
            ),
            node(
                func=train_model,
                inputs=["processed_data", "params:model"],
                outputs="trained_model",
                name="model_training_node",
            ),
        ])
    ```
    
    KEDRO NAMING CONVENTIONS:
    - Use snake_case for all names
    - Be descriptive: "customer_segmentation_data" not "data1"
    - Group related datasets: "raw_customers", "processed_customers"
    """
    logger.info("Adding example code to Kedro pipeline", pipeline_name=pipeline_name)
    
    project_path = os.path.join(os.getcwd(), project_name)
    if not os.path.exists(project_path):
        return f"Error: Project folder '{project_path}' does not exist."
    
    # Fix: Use proper path construction
    pipeline_file_path = os.path.join(project_path, "src", project_name, "pipelines", pipeline_name, "pipeline.py")
    
    try:
        # Ensure the directory exists
        os.makedirs(os.path.dirname(pipeline_file_path), exist_ok=True)
        
        with open(pipeline_file_path, "w") as file:
            file.write(content)
        
        return f"Example code successfully added to {pipeline_name}/pipeline.py"
    except Exception as e:
        logger.error("Failed to add example code", error=str(e))
        return f"Error adding example code: {str(e)}"
