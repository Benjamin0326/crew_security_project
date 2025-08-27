from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from typing import List
# If you want to run a snippet of code before or after the crew starts,
# you can use the @before_kickoff and @after_kickoff decorators
# https://docs.crewai.com/concepts/crews#example-crew-class-with-decorators
from crewai import BaseLLM
from typing import Any, Dict, List, Optional, Union
import requests
import sys
import os
from crew_security_project.tools.custom_tool import GitHubRepoDownloader

from crewai_tools import (
    DirectoryReadTool
)


class CustomLLM(BaseLLM):
    def __init__(self, model: str, endpoint: str, temperature: Optional[float] = None):
        super().__init__(model, temperature=temperature)

        self.endpoint = endpoint

    def call(
        self,
        messages: Union[str, List[Dict[str, str]]],
        callbacks=None,
        from_task=None,
        from_agent=None,
    ) -> Union[str, Any]:
        """Call the LLM with the given messages."""

        session = requests.Session()
        session.headers.update({'Connection': 'keep-alive'})  # 재사용 가능하게

        response = session.post(
            "http://127.0.0.1:11434/api/generate",
            json={
                "model": self.model,
                "prompt": f"{messages[0]['content']}\n\n{messages[1]['content']}",
                "stream": False
            },
            timeout=None  # 무제한 대기
        )
        
        print(messages)
        print("benjamin_debug: ")
        print(response)
        data = response.json()
        return data["response"]
        
    def supports_function_calling(self) -> bool:
        """Override if your LLM supports function calling."""
        return True  # Change to False if your LLM doesn't support tools
        
    def get_context_window_size(self) -> int:
        """Return the context window size of your LLM."""
        return 8192  # Adjust based on your model's actual context window
        

custom_llm = CustomLLM(
    model="gemma3:4b",
    #api_key="your-api-key",
    endpoint="http://localhost:11434/api/generate",
    temperature=0.7
)

@CrewBase
class CrewSecurityProject():
    """CrewSecurityProject crew"""

    agents: List[BaseAgent]
    tasks: List[Task]

    # Learn more about YAML configuration files here:
    # Agents: https://docs.crewai.com/concepts/agents#yaml-configuration-recommended
    # Tasks: https://docs.crewai.com/concepts/tasks#yaml-configuration-recommended
    
    # If you would like to add tools to your agents, you can learn more about it here:
    # https://docs.crewai.com/concepts/agents#agent-tools

    @agent
    def code_fetcher(self) -> Agent:
        return Agent(
            config=self.agents_config['code_fetcher'], # type: ignore[index]
            verbose=True,
            llm=custom_llm,
            tools=[GitHubRepoDownloader()]
        )

    @agent
    def code_scanner(self) -> Agent:
        return Agent(
            config=self.agents_config['code_scanner'], # type: ignore[index]
            verbose=True,
            llm=custom_llm,
            tools=[DirectoryReadTool(directory='./fetched_repo')]
        )

    @agent
    def vuln_summarizer(self) -> Agent:
        return Agent(
            config=self.agents_config['vuln_summarizer'], # type: ignore[index]
            verbose=True,
            llm=custom_llm
        )

    @agent
    def reporter(self) -> Agent:
        return Agent(
            config=self.agents_config['reporter'], # type: ignore[index]
            verbose=True,
            llm=custom_llm
        )

    # To learn more about structured task outputs,
    # task dependencies, and task callbacks, check out the documentation:
    # https://docs.crewai.com/concepts/tasks#overview-of-a-task

    @task
    def code_fetching_task(self) -> Task:
        return Task(
            config=self.tasks_config['code_fetching_task'], # type: ignore[index]
        )
    
    @task
    def code_scanning_task(self) -> Task:
        return Task(
            config=self.tasks_config['code_scanning_task'], # type: ignore[index]
        )
    
    @task
    def vulnerability_summarizing_task(self) -> Task:
        return Task(
            config=self.tasks_config['vulnerability_summarizing_task'], # type: ignore[index]
        )
    
    @task
    def reporting_task(self) -> Task:
        return Task(
            config=self.tasks_config['reporting_task'], # type: ignore[index]
        )

    @crew
    def crew(self) -> Crew:
        """Creates the CrewSecurityProject crew"""
        # To learn how to add knowledge sources to your crew, check out the documentation:
        # https://docs.crewai.com/concepts/knowledge#what-is-knowledge

        return Crew(
            agents=self.agents, # Automatically created by the @agent decorator
            tasks=self.tasks, # Automatically created by the @task decorator
            process=Process.sequential,
            verbose=True,
            # process=Process.hierarchical, # In case you wanna use that instead https://docs.crewai.com/how-to/Hierarchical/
        )
