import os
from dotenv import load_dotenv

from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI
from langchain_core.tools import Tool
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain import hub
from langchain.agents import (
    create_react_agent,
    AgentExecutor
)


information = "Raman udovich Epam LinkedIn Belarus"


def test_1():
    load_dotenv()

    print("Hello from llm-learning!")
    print("OPENAI_API_KEY:", os.getenv("OPENAI_API_KEY"))
    print("LANGCHAIN_TRACING_V2:", os.getenv("LANGCHAIN_TRACING_V2"))

    summary_template = """
        given the information {information} about a person from I want you to create:
            1. a short summary
            2. two interesting facts about them
    """
    summary_prompt_template = PromptTemplate(input_variables=["information"], template=summary_template)

    # Use gpt-3.5-turbo which is much cheaper than gpt-4
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    chain = summary_prompt_template | llm | StrOutputParser()
    result = chain.invoke({"information": information})
    print(result)


def get_person_url_tavily(name: str) -> str:
    search = TavilySearchResults()
    result = search.run(name)
    return result


def test_2():
    load_dotenv()

    print("Hello from llm-learning!")
    print("OPENAI_API_KEY:", os.getenv("OPENAI_API_KEY"))
    print("LANGCHAIN_TRACING_V2:", os.getenv("LANGCHAIN_TRACING_V2"))
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    summary_template = """
        given the information {information} about a person from I want you to get LinkedIn URL
    """
    summary_prompt_template = PromptTemplate(input_variables=["information"], template=summary_template)

    tools_for_agent = [
        Tool(
            name="Crawl Google 4 LinkedIn profile page",
            func=get_person_url_tavily,
            description="useful for when you need to look up a person's details like URL"
        )
    ]

    react_promt = hub.pull("hwchase17/react")
    agent = create_react_agent(llm=llm, tools=tools_for_agent, prompt=react_promt)
    agent_executor = AgentExecutor(agent=agent, tools=tools_for_agent, verbose=True)
    result = agent_executor.invoke({"input": summary_prompt_template.format_prompt(information=information)})
    info = result['output']
    return info


def test_3():
    load_dotenv()
    user_url = test_2()

    summary_template = """
        given the information {information} based on person's linkedin url from I want you to create:
            1. a short summary
            2. two interesting facts about them
    """
    summary_prompt_template = PromptTemplate(input_variables=["information"], template=summary_template)

    # Use gpt-3.5-turbo which is much cheaper than gpt-4
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    chain = summary_prompt_template | llm | StrOutputParser()
    result = chain.invoke({"information": user_url})
    print(result)


if __name__ == "__main__":
    test_3()
