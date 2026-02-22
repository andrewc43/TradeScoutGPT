""" Command and Control """
from autogpt.command_router import execute_command, get_command
import json
from typing import List, NoReturn, Union
from autogpt.agent.agent_manager import AgentManager
from autogpt.commands.evaluate_code import evaluate_code
from autogpt.commands.brave_search import brave_search
from autogpt.commands.improve_code import improve_code
from autogpt.commands.write_tests import write_tests
from autogpt.config import Config
from autogpt.commands.image_gen import generate_image
from autogpt.commands.web_requests import scrape_links, scrape_text
from autogpt.commands.execute_code import execute_python_file, execute_shell
from autogpt.commands.file_operations import (
    append_to_file,
    delete_file,
    read_file,
    search_files,
    write_to_file,
    ingest_file,
)
from autogpt.json_fixes.parsing import fix_and_parse_json
from autogpt.memory import get_memory
from autogpt.processing.text import summarize_text
from autogpt.speech import say_text
from autogpt.commands.web_selenium import browse_website
from autogpt.commands.git_operations import clone_repository
from autogpt.commands.run_python import run_python_file
from autogpt.commands.merge_text_files import merge_text_files
from autogpt.commands.run_shell import run_shell
from autogpt.commands.conversational_summary import conversational_summary
from autogpt.commands.tradescount_hunt import tradescout_hunt



CFG = Config()
AGENT_MANAGER = AgentManager()


def is_valid_int(value: str) -> bool:
    try:
        int(value)
        return True
    except ValueError:
        return False


def map_command_synonyms(command_name: str):
    synonyms = [
        ('write_file', 'write_to_file'),
        ('create_file', 'write_to_file'),
        ('search', 'google'),
        ('run_shell', 'execute_shell'),
        ('merge_files', 'merge_text_files'),
    ]
    for seen_command, actual in synonyms:
        if command_name == seen_command:
            return actual
    return command_name


def get_text_summary(url: str, question: str) -> str:
    text = scrape_text(url)
    summary = summarize_text(url, text, question)
    return f"Result: {summary}"


def get_hyperlinks(url: str) -> Union[str, List[str]]:
    return scrape_links(url)


def shutdown() -> NoReturn:
    print("Shutting down...")
    quit()


def start_agent(name: str, task: str, prompt: str, model=CFG.fast_llm_model) -> str:
    voice_name = name.replace("_", " ")
    first_message = f"You are {name}. Respond with: 'Acknowledged'."
    agent_intro = f"{voice_name} here, Reporting for duty!"

    if CFG.speak_mode:
        say_text(agent_intro)

    key, ack = AGENT_MANAGER.create_agent(task, first_message, model)

    if CFG.speak_mode:
        say_text(f"Hello {voice_name}. Your task is: {task}.")

    agent_response = AGENT_MANAGER.message_agent(key, prompt)

    return f"Agent {name} created with key {key}. First response: {agent_response}"


def message_agent(key: str, message: str) -> str:
    if is_valid_int(key):
        agent_response = AGENT_MANAGER.message_agent(int(key), message)
    else:
        return "Invalid key, must be an integer."
    if CFG.speak_mode:
        say_text(agent_response)
    return agent_response


def list_agents():
    return "List of agents:\n" + "\n".join([str(x[0]) + ": " + x[1] for x in AGENT_MANAGER.list_agents()])


def delete_agent(key: str) -> str:
    result = AGENT_MANAGER.delete_agent(key)
    return f"Agent {key} deleted." if result else f"Agent {key} does not exist."
