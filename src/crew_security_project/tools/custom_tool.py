from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field

import git
import os


class MyCustomToolInput(BaseModel):
    """Input schema for MyCustomTool."""
    argument: str = Field(..., description="Description of the argument.")

class MyCustomTool(BaseTool):
    name: str = "Name of my tool"
    description: str = (
        "Clear description for what this tool is useful for, your agent will need this information to use it."
    )
    args_schema: Type[BaseModel] = MyCustomToolInput

    def _run(self, argument: str) -> str:
        # Implementation goes here
        return "this is an example of a tool output, ignore it and move along."

class GitHubRepoDownloader(BaseTool):
    name: str = "GitHubRepoDownloader"
    description: str = "Downloads a GitHub repository from a given URL and saves it locally"

    def _run(self, repo_url: str) -> str:
        import os
        import git

        target_dir = "./fetched_repo"
        if os.path.exists(target_dir):
            import shutil
            shutil.rmtree(target_dir)

        git.Repo.clone_from(repo_url, target_dir)
        return f"Repository downloaded to {target_dir}"