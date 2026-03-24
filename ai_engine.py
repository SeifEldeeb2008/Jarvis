"""
Jarvis AI Assistant — Core AI Engine
GPT-4o integration with function-calling for intelligent tool routing.
"""
import json
import datetime
import os
import random
import litellm
from config import AI_PROVIDER, AI_MODEL, OPENAI_API_KEY, ANTHROPIC_API_KEY, GEMINI_API_KEY, OPENAI_API_KEYS

# Set API keys for litellm
os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY
os.environ["ANTHROPIC_API_KEY"] = ANTHROPIC_API_KEY
os.environ["GEMINI_API_KEY"] = GEMINI_API_KEY

# Import tool modules
import pc_control
import screen_analyzer
import notes as notes_module


# ─── Tool Definitions for OpenAI Function Calling ──────────────────────

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "open_application",
            "description": "Open an application on the PC by its name (e.g., 'notepad', 'chrome', 'calculator', 'vscode')",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "The name of the application to open"}
                },
                "required": ["name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "close_application",
            "description": "Close a running application by its name",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "The name of the application to close"}
                },
                "required": ["name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "type_text",
            "description": "Type text using the keyboard as if the user is typing it",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {"type": "string", "description": "The text to type"}
                },
                "required": ["text"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "press_key",
            "description": "Press a keyboard key or shortcut (e.g., 'enter', 'ctrl+c', 'alt+tab', 'ctrl+s')",
            "parameters": {
                "type": "object",
                "properties": {
                    "key": {"type": "string", "description": "The key or shortcut to press"}
                },
                "required": ["key"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "click_at",
            "description": "Click at specific screen coordinates",
            "parameters": {
                "type": "object",
                "properties": {
                    "x": {"type": "integer", "description": "X coordinate"},
                    "y": {"type": "integer", "description": "Y coordinate"},
                    "button": {"type": "string", "enum": ["left", "right", "middle"], "description": "Mouse button"}
                },
                "required": ["x", "y"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "scroll",
            "description": "Scroll the screen up or down",
            "parameters": {
                "type": "object",
                "properties": {
                    "amount": {"type": "integer", "description": "Positive to scroll up, negative to scroll down"}
                },
                "required": ["amount"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "analyze_screen",
            "description": "Take a screenshot and analyze what's currently on the screen",
            "parameters": {
                "type": "object",
                "properties": {
                    "prompt": {"type": "string", "description": "Optional specific question about the screen content"}
                },
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_screen_text",
            "description": "Extract all readable text from the screen",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "take_screenshot",
            "description": "Take a screenshot and save it",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_web",
            "description": "Search the web using Google in the default browser",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "The search query"}
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "open_url",
            "description": "Open a URL in the default web browser",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "The URL to open"}
                },
                "required": ["url"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "open_file",
            "description": "Open a file with its default application",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {"type": "string", "description": "The path to the file to open"}
                },
                "required": ["filepath"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "write_note",
            "description": "Save a note with a title and content. Notes are saved as markdown files.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "The title of the note"},
                    "content": {"type": "string", "description": "The content of the note"}
                },
                "required": ["title", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_note",
            "description": "Read a previously saved note by its title",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "The title of the note to read"}
                },
                "required": ["title"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_notes",
            "description": "List all saved notes",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_note",
            "description": "Delete a note by its title",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "The title of the note to delete"}
                },
                "required": ["title"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_notes",
            "description": "Search for a query string across all saved notes",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "The text to search for"}
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "run_shell_command",
            "description": "Run a shell/PowerShell command on the PC and return the output",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {"type": "string", "description": "The command to execute"}
                },
                "required": ["command"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_windows",
            "description": "List all currently open/visible windows",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "focus_window",
            "description": "Bring a window to the foreground and focus it",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Title or partial title of the window"}
                },
                "required": ["title"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "minimize_window",
            "description": "Minimize a window by its title",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Title or partial title of the window"}
                },
                "required": ["title"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "maximize_window",
            "description": "Maximize a window by its title",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Title or partial title of the window"}
                },
                "required": ["title"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_clipboard",
            "description": "Get the current clipboard content",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "set_clipboard",
            "description": "Copy text to the clipboard",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {"type": "string", "description": "Text to copy to clipboard"}
                },
                "required": ["text"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_screen_size",
            "description": "Get the screen resolution",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    }
]


# ─── Tool Executor ──────────────────────────────────────────────────────

def execute_tool(tool_name: str, args: dict) -> str:
    """Execute a tool call and return the result as a string."""
    try:
        match tool_name:
            # PC Control
            case "open_application":
                return pc_control.open_application(args["name"])
            case "close_application":
                return pc_control.close_application(args["name"])
            case "type_text":
                return pc_control.type_text(args["text"])
            case "press_key":
                return pc_control.press_key(args["key"])
            case "click_at":
                return pc_control.click_at(args["x"], args["y"], args.get("button", "left"))
            case "scroll":
                return pc_control.scroll(args["amount"])
            case "move_mouse":
                return pc_control.move_mouse(args["x"], args["y"])
            case "list_windows":
                return pc_control.list_windows()
            case "focus_window":
                return pc_control.focus_window(args["title"])
            case "minimize_window":
                return pc_control.minimize_window(args["title"])
            case "maximize_window":
                return pc_control.maximize_window(args["title"])
            case "open_file":
                return pc_control.open_file(args["filepath"])
            case "open_url":
                return pc_control.open_url(args["url"])
            case "search_web":
                return pc_control.search_web(args["query"])
            case "run_shell_command":
                return pc_control.run_shell_command(args["command"])
            case "get_clipboard":
                return pc_control.get_clipboard()
            case "set_clipboard":
                return pc_control.set_clipboard(args["text"])
            case "get_screen_size":
                return pc_control.get_screen_size()

            # Screen
            case "analyze_screen":
                return screen_analyzer.analyze_screen(prompt=args.get("prompt"))
            case "get_screen_text":
                return screen_analyzer.get_screen_text()
            case "take_screenshot":
                path = screen_analyzer.take_screenshot()
                return f"Screenshot saved to: {path}"

            # Notes
            case "write_note":
                return notes_module.write_note(args["title"], args["content"])
            case "read_note":
                return notes_module.read_note(args["title"])
            case "list_notes":
                return notes_module.list_notes()
            case "delete_note":
                return notes_module.delete_note(args["title"])
            case "search_notes":
                return notes_module.search_notes(args["query"])

            case _:
                return f"Unknown tool: {tool_name}"
    except Exception as e:
        return f"Error executing {tool_name}: {e}"


# ─── AI Engine ──────────────────────────────────────────────────────────

SYSTEM_PROMPT = """You are Jarvis, an advanced AI assistant controlling the user's Windows PC.

You are helpful, intelligent, and efficient. You speak with a professional yet friendly tone, similar to the Jarvis AI from Iron Man.

Your capabilities:
- Open, close, and manage applications
- Control the keyboard and mouse
- Take and analyze screenshots
- Search the web
- Create, read, and manage notes
- Run shell commands
- Read and manage the clipboard
- Summarize and explain content

Guidelines:
- Be proactive: if the user's request requires multiple steps, execute them in sequence
- Be concise in responses unless the user asks for detailed explanations
- When analyzing the screen, be thorough and describe what you see
- When creating notes, use clear markdown formatting
- For dangerous operations (deleting files, running risky commands), confirm with the user first
- Always tell the user what you're doing as you do it
- Use the current date/time when relevant: {datetime}
- If you don't have a tool for something, explain what you would need

Remember: You ARE Jarvis. Respond in character."""


class JarvisAI:
    """Core AI engine with conversation memory and tool execution."""

    def __init__(self):
        self.model = AI_MODEL
        self.conversation_history = []
        self._init_system_prompt()

    def _init_system_prompt(self):
        """Initialize with the system prompt."""
        self.conversation_history = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT.format(
                    datetime=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                )
            }
        ]

    def process(self, user_input: str, on_tool_call=None) -> str:
        """
        Process a user command and return the AI's response.
        May execute tools as needed.
        
        Args:
            user_input: The user's text command
            on_tool_call: Optional callback(tool_name, result) for status updates
        
        Returns:
            The AI's final text response
        """
        # Add user message
        self.conversation_history.append({
            "role": "user",
            "content": user_input
        })

        # Update datetime in system prompt
        self.conversation_history[0]["content"] = SYSTEM_PROMPT.format(
            datetime=datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )

        try:
            def attempt_completion(**kwargs):
                if not OPENAI_API_KEYS:
                    return litellm.completion(**kwargs)
                
                last_err = None
                keys_to_try = random.sample(OPENAI_API_KEYS, min(3, len(OPENAI_API_KEYS)))
                for key in keys_to_try:
                    try:
                        os.environ["OPENAI_API_KEY"] = key
                        return litellm.completion(api_key=key, **kwargs)
                    except Exception as e:
                        last_err = e
                        print(f"OpenAI API Key {key[:10]}... failed: {e}")
                        continue
                if last_err is not None:
                    raise Exception(f"All {len(keys_to_try)} attempted API keys failed. Double check that the provided keys in config.py are valid. Last Error: {last_err}")
                raise Exception("Failed to complete an API call with available keys")

            # Make API call with tools
            response = attempt_completion(
                model=self.model,
                messages=self.conversation_history,
                tools=TOOLS,
                tool_choice="auto",
                max_tokens=2000,
                temperature=0.7
            )

            message = response.choices[0].message

            # Process tool calls if any
            max_iterations = 10  # safety limit
            iteration = 0

            while message.tool_calls and iteration < max_iterations:
                iteration += 1

                # Add assistant message with tool calls
                self.conversation_history.append({
                    "role": "assistant",
                    "content": message.content,
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments
                            }
                        }
                        for tc in message.tool_calls
                    ]
                })

                # Execute each tool call
                for tool_call in message.tool_calls:
                    fn_name = tool_call.function.name
                    fn_args = json.loads(tool_call.function.arguments)

                    if on_tool_call:
                        on_tool_call(fn_name, f"Executing: {fn_name}({fn_args})")

                    result = execute_tool(fn_name, fn_args)

                    if on_tool_call:
                        on_tool_call(fn_name, f"Result: {result[:200]}")

                    # Add tool result
                    self.conversation_history.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": str(result)
                    })

                # Get next response (might have more tool calls)
                response = attempt_completion(
                    model=self.model,
                    messages=self.conversation_history,
                    tools=TOOLS,
                    tool_choice="auto",
                    max_tokens=2000,
                    temperature=0.7
                )
                message = response.choices[0].message

            # Final text response
            final_text = message.content or "Done."
            self.conversation_history.append({
                "role": "assistant",
                "content": final_text
            })

            # Trim history if too long (keep system + last 40 messages)
            if len(self.conversation_history) > 50:
                self.conversation_history = (
                    self.conversation_history[:1] +
                    self.conversation_history[-40:]
                )

            return final_text

        except Exception as e:
            error_msg = f"I encountered an error: {e}"
            self.conversation_history.append({
                "role": "assistant",
                "content": error_msg
            })
            return error_msg

    def clear_history(self):
        """Reset conversation history."""
        self._init_system_prompt()
        return "Conversation history cleared. Starting fresh."
