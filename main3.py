import os
import importlib.metadata
# 1. CRITICAL: Bypass CrewAI's OpenAI check
os.environ["OPENAI_API_KEY"] = "NA"

from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process
from langchain_google_genai import ChatGoogleGenerativeAI
from crewai_tools import FileWriterTool
from crewai.tools import tool

# 2. Load Env
load_dotenv()

# 3. Check for Google Key
if not os.getenv("GOOGLE_API_KEY"):
    print("ERROR: GOOGLE_API_KEY is missing from .env file!")
    exit(1)

# 4. Define the LLM (Gemini 2.5 Flash as we discussed)
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    verbose=True,
    temperature=0.5,
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

# 5. --- NEW CUSTOM TOOL: Environment Checker ---
@tool("check_installed_libraries")
def check_libs(dummy_arg: str):
    """Checks the local Python environment and returns a list of all installed packages. 
    Use this to ensure you don't suggest code that won't run."""
    # Using the modern, built-in standard for reading installed packages
    installed_packages = [dist.metadata['Name'] for dist in importlib.metadata.distributions()]
    return f"The following libraries are available on this machine: {', '.join(installed_packages)}"

# 6. Initialize Tools
file_writer_tool = FileWriterTool()
env_tool = check_libs

# --- INTERACTIVE SECTION ---
print("\n WELCOME TO YOUR ENVIRONMENT-AWARE AI SOFTWARE HOUSE ")
print("-------------------------------------------------------")
user_topic = input("Step 1: What do you want to build? ")
user_filename = input("Step 2: What should the file be named? ")
print(f"\nAcknowledged. Scanning environment and building: '{user_topic}'...\n")

# 7. Define Agents (Updated with Environment Constraints)
manager = Agent(
    role='Product Manager',
    goal=f'Plan software structures. Use the check_installed_libraries tool to see what is available.',
    backstory='''You are a strategic lead. Before planning, you ALWAYS check the environment 
    using your tool to ensure the Junior Developer only uses libraries we actually have.''',
    llm=llm,
    verbose=True,
    allow_delegation=False,
    tools=[env_tool],
    max_rpm=15
)

coder = Agent(
    role='Junior Python Developer',
    goal=f'Write Python code for {user_topic} based on the PMs plan.',
    backstory='''You are a developer who writes code. You MUST strictly follow the PM's 
    technical plan and avoid using any libraries not mentioned as available.''',
    llm=llm,
    verbose=True,
    allow_delegation=False,
    max_rpm=15
)

qa_engineer = Agent(
    role='Senior QA Engineer',
    goal='Review code, FIX syntax errors, and save the final file.',
    backstory='''You are a strict reviewer. You verify that the code is syntactically 
    correct and does not attempt to import missing libraries. You fix errors and save.''',
    llm=llm,
    verbose=True,
    allow_delegation=False,
    tools=[file_writer_tool] , #allows the agent to create and write text into a physical file on computer's hard drive
    max_rpm=15
)

# 8. Define Tasks
task1 = Task(
    description=f'''1. Use the check_installed_libraries tool. 
    2. Based on the available libraries, create a technical plan for a {user_topic}.''',
    expected_output='A technical plan that only uses locally available libraries.',
    agent=manager
)

task2 = Task(
    description=f'Write the Python code for {user_topic}. Return as a raw string.',
    expected_output='A valid Python code string.',
    agent=coder,
    context=[task1]
)

task3 = Task(
    description=f'''Review the code for {user_topic}. Fix syntax/import errors. 
    Save the final version to "{user_filename}".''',
    expected_output=f'File "{user_filename}" successfully saved.',
    agent=qa_engineer,
    context=[task2]
)

# 9. Create and Run Crew
crew = Crew(
    agents=[manager, coder, qa_engineer],
    tasks=[task1, task2, task3],
    process=Process.sequential,
    verbose=True
)

try:
    result = crew.kickoff()
    print(f"\n## SUCCESS! '{user_filename}' is ready. ##\n")
except Exception as e:
    print(f"\nERROR: {e}")