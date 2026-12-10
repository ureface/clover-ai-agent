#  Clover CLI Agent

## Features
 
- Streaming chat with Ollama or OpenAI
- Tool calling for shell commands and file create, read, edit and delete
- Confirmation prompts before commands run or files change
- Step-by-step planning for tasks that need it
- Saved sessions that you can resume, switch, rename, export and delete
- Long-term memory stored in `AGENT_MEMORY.md`


## Commands
 
| Command | Description |
|---|---|
| `/help` | Show all commands |
| `/provider` | Switch between Ollama and OpenAI |
| `/model` | Switch the model |
| `/session` | Open or delete sessions |
| `/title` | Rename the current session |
| `/status` | Show session info and context usage |
| `/history` | Show the conversation |
| `/retry` | Resend the conversation to get a new reply |
| `/save` | Save the session |
| `/clear` | Reset the conversation history |
| `/export` | Export the conversation to Markdown |
| `/distill` | Summarize the session into long-term memory |
| `/compress` | Distill, then keep only the last 4 messages |
| `/prompt-system` | View or edit the global system prompt |
| `/prompt-session` | Add instructions for the current session only |
| `/tools` | List the agent's tools |
| `/permissions` | Manage allowed shell commands |
| `/file <path>` | Edit a file (the `read` action does not display it yet) |
| `/files-tree` | Show the workspace tree |
| `/quit` | Save and exit |


## Project structure
 
```
├── __main__.py    # entry point
├── agent/         # agent loop, sessions, memory distillation
├── commands/      # slash commands
├── config/        # settings and loader
├── llm/           # model providers
└── tools/         # shell and file tools, permissions
```
