"""
Daily Use AI Agents - Reflex Web Application
Built with Reflex, LangChain, LangGraph, and OpenAI

This app allows users to:
1. Convert HTML files to PNG images
2. Compress PDF files
3. Split PDF files into multiple documents
4. Extract pages from PDF files

All through natural language interaction with an AI agent.
"""

# Import required libraries
import reflex as rx  # Reflex web framework for building reactive UIs
from pathlib import Path  # For handling file paths
import os  # For file system operations
import time  # For timestamps and time-based operations
from typing import List, Dict, Optional, Any  # Type hints for better code clarity

# Import the AI agent that orchestrates tool execution
from daily_use_agents.agent import get_agent


class Message(rx.Base):
    """
    Represents a single chat message in the conversation.
    
    Attributes:
        role: Either 'user' (message from user) or 'assistant' (AI response)
        content: The actual text content of the message
        timestamp: When the message was created (Unix timestamp)
    """
    role: str  # 'user' or 'assistant'
    content: str
    timestamp: float = 0.0


class State(rx.State):
    """
    Application state management - stores all data that can change during the session.
    Reflex uses this to automatically update the UI when state changes.
    """
    
    # === Chat-related state ===
    messages: List[Message] = []  # List of all chat messages in the conversation
    user_input: str = ""  # Current text in the input box
    processing: bool = False  # True when AI is processing a request
    
    # === File upload state ===
    uploaded_files: List[str] = []  # Names of files that have been uploaded
    uploaded_file_path: str = ""  # Full path to the currently uploaded file
    upload_status: str = "Upload a file to get started"  # Status message for upload
    
    # === Download state ===
    download_files: List[Dict[str, str]] = []  # List of files available for download
    # Each dict contains: {"name": filename, "path": full_path, "timestamp": creation_time}
    
    async def handle_upload(self, files: List[rx.UploadFile]):
        """
        Handle file upload from the user.
        This runs when user selects/drops a file in the upload area.
        
        Steps:
        1. Validate that a file was selected
        2. Create uploads directory if it doesn't exist
        3. Save the uploaded file to disk
        4. Update state with file information
        5. Send a confirmation message to chat
        """
        # Check if any file was selected
        if not files:
            self.upload_status = "No file selected"
            return
        
        # Get the first file (we only allow single file upload)
        file = files[0]
        
        # Create uploads directory to store uploaded files
        upload_dir = "./uploads"
        os.makedirs(upload_dir, exist_ok=True)
        
        # Read the file data from the upload
        upload_data = await file.read()
        filename = file.filename
        file_path = os.path.join(upload_dir, filename)
        
        # Write the file to disk
        with open(file_path, "wb") as f:
            f.write(upload_data)
        
        # Store the absolute path for later use by tools
        self.uploaded_file_path = os.path.abspath(file_path)
        # Add filename to the list of uploaded files
        self.uploaded_files.append(filename)
        # Update status message
        self.upload_status = f"✓ Uploaded: {filename}"
        
        # Add a confirmation message to the chat
        self.messages.append(
            Message(
                role="assistant",
                content=f"📎 File uploaded: {filename}\nWhat would you like me to do with it?",
                timestamp=time.time()
            )
        )
    
    async def send_message(self):
        """
        Process user's message and get AI response.
        This is the main function that handles the chat interaction.
        
        Flow:
        1. Validate user input
        2. Add user message to chat
        3. Show "Working..." indicator
        4. Send request to AI agent with uploaded file (if any)
        5. Process AI response and remove file paths for security
        6. Check for newly created output files and add to download list
        7. Display AI response in chat
        """
        # Don't process empty messages
        if not self.user_input.strip():
            return
        
        # === Step 1: Add user's message to chat ===
        user_msg = Message(
            role="user",
            content=self.user_input,
            timestamp=time.time()
        )
        self.messages.append(user_msg)
        
        # Save user input before clearing (needed for agent processing)
        user_input_text = self.user_input
        # Clear the input box immediately for better UX
        self.user_input = ""
        # Mark as processing to potentially show loading state
        self.processing = True
        
        # === Step 2: Show "Working..." indicator ===
        thinking_msg = Message(
            role="assistant",
            content="⚙️ Working...",
            timestamp=time.time()
        )
        self.messages.append(thinking_msg)
        
        # Yield to update UI before processing (shows Working... message)
        yield
        
        # === Step 3: Process with AI agent ===
        try:
            # Get the singleton agent instance
            agent = get_agent()
            # Send user's request to agent along with uploaded file path
            response = agent.process_request(
                user_input_text,
                file_path=self.uploaded_file_path if self.uploaded_file_path else None
            )
            
            # === Step 4: Remove file paths from response (SECURITY) ===
            # This prevents exposing server file structure to users
            response = response.replace(os.getcwd(), "[output folder]")
            response = response.replace("./uploads/", "")
            response = response.replace("./outputs/", "")
            for pattern in ["images/", "compressed/", "split/", "extracted/"]:
                response = response.replace(pattern, "")
            
            # === Step 5: Check for newly created output files ===
            # These are the directories where tools save their output
            output_dirs = [
                "./outputs/images",      # HTML to PNG conversions
                "./outputs/compressed",  # Compressed PDFs
                "./outputs/split",       # Split PDF parts
                "./outputs/extracted"    # Extracted PDF pages
            ]
            
            # Scan each output directory for recently created files
            for output_dir in output_dirs:
                if os.path.exists(output_dir):
                    # Get all files sorted by modification time (newest first)
                    files = sorted(
                        Path(output_dir).glob("*"),
                        key=lambda x: x.stat().st_mtime,
                        reverse=True
                    )
                    # Add ALL files created within last 10 seconds
                    # This ensures we capture all split PDF parts
                    for file in files:
                        if time.time() - file.stat().st_mtime < 10:
                            # Avoid duplicates in download list
                            if not any(df["path"] == str(file) for df in self.download_files):
                                self.download_files.append({
                                    "name": file.name,
                                    "path": str(file),
                                    "timestamp": time.time()
                                })
        except Exception as e:
            # If anything goes wrong, show error to user
            response = f"Error: {str(e)}"
        
        # === Step 6: Remove "Working..." message and show actual response ===
        self.messages = [msg for msg in self.messages if msg.content != "⚙️ Working..."]
        
        # Add AI's response to chat
        assistant_msg = Message(
            role="assistant",
            content=response,
            timestamp=time.time()
        )
        self.messages.append(assistant_msg)
        self.processing = False
    
    def clear_chat(self):
        """
        Reset the entire chat session.
        Clears all messages, uploaded files, and download files.
        Useful for starting a fresh conversation.
        """
        self.messages = []
        self.uploaded_file_path = ""
        self.uploaded_files = []
        self.upload_status = "Upload a file to get started"
        self.download_files = []
    
    def download_file(self, file_path: str, filename: str):
        """
        Trigger file download to user's browser.
        
        Args:
            file_path: Full path to the file on server
            filename: Name to use when downloading
            
        Returns:
            Reflex download event that triggers browser download
        """
        # Read file content as binary data
        with open(file_path, 'rb') as f:
            file_data = f.read()
        # Return download event with file data and filename
        return rx.download(data=file_data, filename=filename)


def message_bubble(message: Message) -> rx.Component:
    """
    Render a single chat message as a styled bubble.
    
    User messages appear on the right in blue.
    Assistant messages appear on the left in gray.
    
    Args:
        message: The Message object to render
        
    Returns:
        A Reflex box component containing the styled message
    """
    return rx.box(
        rx.box(
            # The actual message text
            rx.text(
                message.content,
                size="3",
                color="#2d3748",
                white_space="pre-wrap",  # Preserve line breaks in text
            ),
            # Conditional styling based on message role
            background=rx.cond(
                message.role == "user",
                "#e3f2fd",  # Light blue for user
                "#f5f5f5"   # Light gray for assistant
            ),
            border=rx.cond(
                message.role == "user",
                "1px solid #90caf9",  # Blue border for user
                "1px solid #e0e0e0"   # Gray border for assistant
            ),
            border_radius="12px",
            padding="1em 1.2em",
            max_width="80%",  # Don't let bubbles span full width
            box_shadow="0 1px 3px rgba(0, 0, 0, 0.1)",
        ),
        width="100%",
        display="flex",
        # Align user messages to right, assistant to left
        justify_content=rx.cond(
            message.role == "user",
            "flex-end",
            "flex-start"
        ),
        margin_bottom="1em",
    )


def chat_interface() -> rx.Component:
    """
    Create the main chat interface UI.
    
    This is the primary component that contains:
    - Header with title and description
    - Scrollable chat messages area
    - Download section for generated files
    - File upload status indicator
    - Input area with attach button, text input, and send button
    - Clear chat button
    
    Returns:
        A vertical stack of UI components forming the complete chat interface
    """
    return rx.vstack(
        # === HEADER SECTION ===
        rx.heading(
            "Daily Use Agent",
            size="8",
            color="#2d3748",
            margin_bottom="0.5em",
        ),
        rx.text(
            "Ask me to convert HTML to images, compress PDFs, or split/extract PDF pages",
            color="#4a5568",
            size="3",
            margin_bottom="1.5em",
        ),
        
        # === CHAT MESSAGES AREA ===
        rx.box(
            # Render each message in the messages list
            rx.foreach(
                State.messages,
                message_bubble,
            ),
            id="chat-messages",  # ID used for auto-scroll
            width="100%",
            height="450px",
            overflow_y="auto",  # Enable vertical scrolling
            padding="1em",
            background="white",
            border_radius="12px",
            border="1px solid #e2e8f0",
            box_shadow="0 2px 4px rgba(0, 0, 0, 0.05)",
            margin_bottom="1em",
        ),
        # JavaScript to auto-scroll chat to bottom when new messages arrive
        rx.script("""
            // Auto-scroll chat to bottom when new messages arrive
            const chatBox = document.getElementById('chat-messages');
            if (chatBox) {
                chatBox.scrollTop = chatBox.scrollHeight;
            }
        """),
        
        # === DOWNLOAD SECTION ===
        # Only shown when there are files available to download
        rx.cond(
            State.download_files.length() > 0,
            rx.box(
                rx.vstack(
                    # Header with download icon
                    rx.hstack(
                        rx.icon("download", color="#1C1D1D", size=18),
                        rx.text(
                            "Download Your Files:",
                            weight="bold",
                            size="3",
                            color="#2d3748",
                        ),
                        spacing="2",
                    ),
                    # Render a download button for each file
                    rx.foreach(
                        State.download_files,
                        lambda file: rx.button(
                            rx.hstack(
                                rx.icon("file-down", size=16),
                                rx.text(
                                    file["name"],  # Show filename
                                    size="2",
                                    weight="medium",
                                ),
                                spacing="2",
                            ),
                            variant="soft",
                            color_scheme="green",
                            size="2",
                            width="100%",
                            # Click handler to download the file
                            on_click=State.download_file(file["path"], file["name"]),
                        )
                    ),
                    spacing="2",
                    align_items="stretch",
                    width="100%",
                ),
                padding="1em",
                background="#f0fdf4",  # Light green background
                border="1px solid #86efac",
                border_radius="8px",
                margin_bottom="1em",
                width="100%",
            ),
        ),
        
        # === FILE UPLOAD STATUS ===
        # Shows a compact indicator when a file has been uploaded
        rx.cond(
            State.uploaded_files.length() > 0,
            rx.box(
                rx.hstack(
                    rx.icon("circle-check-big", color="#059669", size=16),
                    rx.text(
                        State.uploaded_files[-1],  # Show most recent upload
                        color="#047857",
                        weight="medium",
                        size="2",
                    ),
                    spacing="2",
                ),
                padding="0.6em 1em",
                background="#f0fdf4",
                border="1px solid #86efac",
                border_radius="8px",
                margin_bottom="0.8em",
                width="100%",
            ),
        ),
        
        # === INPUT AREA ===
        # Contains: attach button, text input, and send button in one row
        rx.hstack(
            # --- File Attach Button ---
            # Hidden file upload widget with custom paperclip icon trigger
            rx.upload(
                rx.icon(
                    "paperclip", 
                    size=18, 
                    color="#6b7280",
                    cursor="pointer",
                    _hover={"color": "#374151"},
                ),
                id="file_upload",
                accept={
                    "text/html": [".html", ".htm"],  # Accept HTML files
                    "application/pdf": [".pdf"],      # Accept PDF files
                },
                multiple=False,  # Only allow single file upload
                on_drop=State.handle_upload(rx.upload_files(upload_id="file_upload")),
                border="none",
                padding="0",
            ),
            
            # --- Text Input Box ---
            rx.input(
                placeholder="Type your message here...",
                value=State.user_input,  # Bind to state
                on_change=State.set_user_input,  # Update state on typing
                size="3",
                flex="1",  # Take up remaining horizontal space
                background="white",
                color="#1a202c",  # Dark text color
                border="none",
                _placeholder={
                    "color": "#6b7280",  # Visible gray for placeholder
                    "opacity": 1,
                },
                _focus={
                    "outline": "none",  # Remove default focus outline
                },
                font_weight="400",
            ),
            
            # --- Send Button ---
            rx.box(
                rx.icon("send", size=18, color="white"),
                padding="0.5em",
                background="#3b82f6",  # Blue background
                border_radius="6px",
                cursor="pointer",
                display="flex",
                align_items="center",
                justify_content="center",
                _hover={
                    "background": "#2563eb",  # Darker blue on hover
                },
                on_click=State.send_message,  # Trigger send when clicked
            ),
            
            spacing="3",
            align_items="center",
            width="100%",
            padding="0.4em 0.6em",
            background="white",
            border="2px solid #e5e7eb",
            border_radius="12px",
        ),
        
        # === CLEAR CHAT BUTTON ===
        # Allows user to reset the conversation
        rx.button(
            rx.hstack(
                rx.icon("trash-2", size=16),
                rx.text("Clear Chat", size="2"),
                spacing="2",
            ),
            on_click=State.clear_chat,  # Clear all messages and state
            background="white",
            color="#4a5568",
            border="1px solid #cbd5e0",
            size="2",
            margin_top="1em",
            _hover={
                "background": "#f7fafc",
            },
        ),
        
        # === CONTAINER SETTINGS ===
        width="100%",
        max_width="900px",  # Limit width for better readability
        margin="0 auto",  # Center on page
        padding="2em",
        spacing="0",
    )


def index() -> rx.Component:
    """
    Main page component - the entry point of the application.
    
    Returns:
        Complete page with cream background and chat interface
    """
    return rx.box(
        # Dark mode toggle button in top right
        rx.color_mode.button(position="top-right"),
        # The main chat interface
        chat_interface(),
        # Page styling
        background="#f8f7f4",  # Cream background color
        min_height="100vh",  # Full viewport height
        padding="2em 1em",
    )


# === APPLICATION SETUP ===
# Create the Reflex app instance
app = rx.App()
# Add the index page as the main route
app.add_page(index, title="Daily Use AI Agents")
