#  Clover CLI Agent 🍀

## Features
 
- Streaming chat with Ollama or OpenAI
- Tool calling for shell commands and file create, read, edit and delete
- Confirmation prompts before commands run or files change
- Step-by-step planning for tasks that need it
- Saved sessions that you can resume, switch, rename, export and delete
- Long-term memory stored in `AGENT_MEMORY.md`


## Requirements

- Python 3.10+
- Linux or macOS
- Ollama running locally (needed at startup, even if you later switch to OpenAI)


## Installation

From the project folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
ollama pull gemma4:e4b
```


## Usage

```bash
python3 .
```

The directory you start from becomes the agent's workspace. To use Clover on another project:

```bash
cd /path/to/your/project
python3 /path/to/clover
```

On startup you can resume a session or create a new one, then read, edit or skip the system prompt. Type a message to chat, or a `/command`.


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


## Configuration

Defaults are in `config/settings.py`. To override them, copy the file and edit the copy, which is ignored by Git:

```bash
cp config/settings.py config/config_local.py
```

| Setting | Default | Description |
|---|---|---|
| `MODEL` | `gemma4:e4b` | Ollama model |
| `BASE_URL` | `http://localhost:11434` | Ollama server address |
| `API_KEY` | empty | Not used yet; `/provider` asks for the OpenAI key |
| `SYSTEM_PROMPT` | `You are a helpful assistant.` | Used when there is no memory file |
| `ROOT_PATH` | `AGENT_MEMORY.md` | Memory file, relative to the workspace |
| `MIN_USER_MESSAGES` | `3` | Messages required before distilling |


## Memory and data

`AGENT_MEMORY.md` holds the global system prompt followed by summaries of up to 6 sessions. Resumed sessions keep the system prompt they were saved with.

Other data is stored in your home directory:

```
~/.agentx/
├── sessions/          # saved conversations
├── exports/           # Markdown exports
└── permissions.json   # shell command permissions
```

Chat messages are not saved after every reply. Use `/save` or `/quit` before closing the terminal.


## Shell permissions

Only allowlisted commands can run, and each one needs your approval.

```
/permissions                  # list
/permissions add <command>    # allow
/permissions pause <command>  # temporarily disallow
/permissions remove <command> # block
```

Changes persist across sessions.

> **Warning:** this is not a sandbox. File tools are limited to the workspace, but shell commands are not. Allowed programs such as `python3`, `node`, `env` and `find` can run other code. Read every command before approving it.


## Project structure
 
```
├── __main__.py    # entry point
├── agent/         # agent loop, sessions, memory distillation
├── commands/      # slash commands
├── config/        # settings and loader
├── llm/           # model providers
└── tools/         # shell and file tools, permissions
```
