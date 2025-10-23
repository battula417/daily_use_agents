"""
LangGraph Agent for Daily Use AI Tools
Uses OpenAI and LangChain to orchestrate tools based on natural language input.
Includes LangSmith integration for monitoring and debugging.
"""
import os
from typing import Annotated, TypedDict, List
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

from daily_use_agents.tools.html_to_image import html_to_image_tool
from daily_use_agents.tools.pdf_compressor import pdf_compressor_tool
from daily_use_agents.tools.pdf_editor import pdf_splitter_tool, extract_pages_tool

# Load environment variables (includes LangSmith configuration)
load_dotenv()

# === LANGSMITH INTEGRATION ===
# LangSmith automatically traces all LangChain/LangGraph operations when enabled.
# Configuration is done via environment variables in .env file:
#   - LANGCHAIN_TRACING_V2=true (enables tracing)
#   - LANGCHAIN_API_KEY=your_key_here (your LangSmith API key)
#   - LANGCHAIN_PROJECT=daily-use-agents (project name in LangSmith dashboard)
#
# What gets monitored:
#   ✓ All chat messages (user input + AI responses)
#   ✓ Tool calls (which tools are invoked and with what parameters)
#   ✓ LangGraph workflow execution (agent decisions and routing)
#   ✓ Errors and exceptions (full stack traces)
#   ✓ Performance metrics (latency, token usage, costs)
#
# View your traces at: https://smith.langchain.com/
# See LANGSMITH_SETUP.md for detailed setup instructions


# Define LangChain tools
@tool
def convert_html_to_png(html_file_path: str) -> str:
    """
    Convert an HTML file to a PNG image.
    Use this when the user wants to convert HTML to an image or screenshot.
    
    Args:
        html_file_path: Path to the HTML file to convert
        
    Returns:
        Success message with path to generated image
    """
    return html_to_image_tool(html_file_path)


@tool
def compress_pdf_file(pdf_file_path: str, quality: str = "ebook") -> str:
    """
    Compress a PDF file to reduce its size.
    Use this when the user wants to compress or reduce the size of a PDF.
    
    Args:
        pdf_file_path: Path to the PDF file to compress
        quality: Quality level - 'screen' (max compression), 'ebook' (balanced), 
                'printer' (high quality), 'prepress' (highest quality)
        
    Returns:
        Success message with compression stats and output path
    """
    return pdf_compressor_tool(pdf_file_path, quality)


@tool
def split_pdf_file(pdf_file_path: str, split_pages: str) -> str:
    """
    Split a PDF file into multiple smaller PDFs at specified page numbers.
    Use this when the user wants to split or divide a PDF into parts.
    
    Args:
        pdf_file_path: Path to the PDF file to split
        split_pages: Comma-separated page numbers where to split (e.g., "3,7,10")
        
    Returns:
        Success message with list of created files
    """
    return pdf_splitter_tool(pdf_file_path, split_pages)


@tool
def extract_pdf_pages(pdf_file_path: str, page_range: str) -> str:
    """
    Extract specific pages from a PDF file.
    Use this when the user wants to extract certain pages from a PDF.
    
    Args:
        pdf_file_path: Path to the PDF file
        page_range: Page range to extract (e.g., "1-5" or "1,3,5-7")
        
    Returns:
        Success message with path to extracted PDF
    """
    return extract_pages_tool(pdf_file_path, page_range)


# Define the agent state
class AgentState(TypedDict):
    """State for the agent graph."""
    messages: Annotated[List[BaseMessage], add_messages]


class DailyUseAgent:
    """
    LangGraph agent that uses OpenAI to determine which tool to use
    based on natural language input.
    """
    
    def __init__(self):
        """Initialize the agent with OpenAI model and tools."""
        # Get API key
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")
        
        # Initialize the LLM
        model_name = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.llm = ChatOpenAI(
            model=model_name,
            temperature=0,
            openai_api_key=api_key
        )
        
        # Define available tools
        self.tools = [
            convert_html_to_png,
            compress_pdf_file,
            split_pdf_file,
            extract_pdf_pages
        ]
        
        # Bind tools to the LLM
        self.llm_with_tools = self.llm.bind_tools(self.tools)
        
        # Build the graph
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow."""
        # Create the graph
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("agent", self._call_model)
        workflow.add_node("tools", ToolNode(self.tools))
        
        # Set entry point
        workflow.set_entry_point("agent")
        
        # Add conditional edges
        workflow.add_conditional_edges(
            "agent",
            self._should_continue,
            {
                "continue": "tools",
                "end": END
            }
        )
        
        # Add edge from tools back to agent
        workflow.add_edge("tools", "agent")
        
        # Compile the graph
        return workflow.compile()
    
    def _call_model(self, state: AgentState) -> dict:
        """Call the LLM with the current state."""
        messages = state["messages"]
        response = self.llm_with_tools.invoke(messages)
        return {"messages": [response]}
    
    def _should_continue(self, state: AgentState) -> str:
        """Determine if we should continue to tools or end."""
        messages = state["messages"]
        last_message = messages[-1]
        
        # If there are tool calls, continue to tools node
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "continue"
        
        # Otherwise, end
        return "end"
    
    def process_request(self, user_input: str, file_path: str = None) -> str:
        """
        Process a user request using the agent.
        
        Args:
            user_input: Natural language request from the user
            file_path: Optional file path that the user uploaded
            
        Returns:
            Agent's response as a string
        """
        # Prepare the initial message
        if file_path:
            message = f"{user_input}\n\nFile path: {file_path}"
        else:
            message = user_input
        
        # Create system message with context
        system_msg = SystemMessage(content="""You are a helpful AI assistant that can perform various tasks with PDFs and HTML files.

Available tools:
1. convert_html_to_png: Convert HTML files to PNG images
2. compress_pdf_file: Compress PDF files to reduce size
3. split_pdf_file: Split PDFs into multiple files
4. extract_pdf_pages: Extract specific pages from PDFs

When a user provides a file path, use it directly in the tool calls.
If the user doesn't provide a file path, ask them to upload a file first.
Be concise and helpful in your responses.""")
        
        # Create the initial state
        initial_state = {
            "messages": [
                system_msg,
                HumanMessage(content=message)
            ]
        }
        
        # Run the graph
        result = self.graph.invoke(initial_state)
        
        # Extract the final response
        messages = result["messages"]
        final_message = messages[-1]
        
        if isinstance(final_message, AIMessage):
            return final_message.content
        
        return str(final_message)
    
    def chat(self, messages: List[dict]) -> str:
        """
        Process a conversation with multiple messages.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            
        Returns:
            Agent's response
        """
        # Convert dict messages to LangChain messages
        lc_messages = []
        for msg in messages:
            if msg["role"] == "system":
                lc_messages.append(SystemMessage(content=msg["content"]))
            elif msg["role"] == "user":
                lc_messages.append(HumanMessage(content=msg["content"]))
            elif msg["role"] == "assistant":
                lc_messages.append(AIMessage(content=msg["content"]))
        
        # Run the graph
        result = self.graph.invoke({"messages": lc_messages})
        
        # Extract the final response
        messages = result["messages"]
        final_message = messages[-1]
        
        if isinstance(final_message, AIMessage):
            return final_message.content
        
        return str(final_message)


# Singleton instance
_agent_instance = None


def get_agent() -> DailyUseAgent:
    """Get or create the singleton agent instance."""
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = DailyUseAgent()
    return _agent_instance
