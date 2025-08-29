import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import HumanMessage
from langchain.globals import set_debug
from dotenv import load_dotenv
load_dotenv()

async def main():
    # Enable verbose debug logging
    set_debug(False)
    
    # Connect to the MCP server (adjust for your transport)
    client = MultiServerMCPClient({
        "sakila": {
            "url": "http://localhost:8000/mcp/",
            "transport": "streamable_http"
        }
    })

    # Load tools from the MCP server
    tools = await client.get_tools()
    
    # Set up OpenAI LLM
    llm = ChatOpenAI(model="gpt-4o", temperature=0)
    
    # Create LangGraph ReAct agent
    agent = create_react_agent(llm, tools)
    
    # Test with invoke
    input_message = {"messages": [HumanMessage(content="list 10 latest films and check their availability")]}
    response = await agent.ainvoke(input_message)
    print("Agent Response:", response['messages'][-1].content)

asyncio.run(main())