import uuid, json
from pathlib import Path
from datetime import datetime, timezone


class Memory:
    def __init__(self, system_prompt: str = "You are a helpful assistant."):
        self.history = []
        self.system_prompt = system_prompt
        self.session = {}
        self.sessions_path = Path.home() / ".agentx" / "sessions"
        self.history.append({"role": "system", "content": self.system_prompt})

    def create_session(self, name: str = "", model: str = "", system_prompt: str = ""):
        self.history = [{"role": "system", "content": system_prompt}]
        session_id = str(uuid.uuid4())
        self.sessions_path.mkdir(parents=True, exist_ok=True)
        session_count = len(list(self.sessions_path.glob("*.json")))
        default_name = f"Session #{session_count + 1}"
        name = " ".join(name.split())

        self.session = {
            "session_id": session_id,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "last_active": datetime.now(timezone.utc).isoformat(),
            "name": name if name else default_name,
            "model": model,
            "system_prompt": str(system_prompt),
            "session_prompt": "",
            "token_count": 0,
            "context_used": 0,
            "distilled_count": 0,
            "context_limit": 256000,
            "messages": [],
        }

        self.system_prompt = self.session.get("system_prompt", "")
        self.session_prompt = self.session.get("session_prompt", "")

    def build_system_message(self) -> str:
        if self.session_prompt:
            return f"{self.system_prompt}\n\nAdditional session instructions:\n{self.session_prompt}"
        return self.system_prompt

    def save_session(self):
        self.session["messages"] = self.history
        session_path = self.sessions_path / f"{self.session['session_id']}.json"

        with open(session_path, "w") as f:
            json.dump(self.session, f, indent=4)

    def load_session(self, session_id: str):
        session_path = self.sessions_path / f"{session_id}.json"
        try:
            with open(session_path, "r") as f:
                self.session = json.load(f)
                self.history = self.session.get("messages", [])
                self.system_prompt = self.session.get("system_prompt", "")
                self.session_prompt = self.session.get("session_prompt", "")
        except (FileNotFoundError, json.JSONDecodeError):
            raise ValueError(f"Session {session_id} not found")

    def switch_session(self, session_id: str):
        self.load_session(session_id)

    def retitled_session(self, new_title: str):
        new_title = " ".join(new_title.split())

        if not new_title:
            return

        self.session["name"] = " ".join(new_title.split())
        self.save_session()

    def list_sessions(self) -> list:
        sessions = []
        for f in self.sessions_path.glob("*.json"):
            try:
                with open(f, "r") as file:
                    session = json.load(file)
                    messages = session.get("messages", [])
                    preview = next((m["content"] for m in messages if m["role"] == "user"), "No messages")
                    sessions.append({
                        "name": session.get("name", "Untitled"),
                        "last_active": session.get("last_active"),
                        "preview": preview,
                        "session_id": session.get("session_id")
                    })
            except (json.JSONDecodeError):
                continue
        sessions.sort(key=lambda s: s["last_active"] or "", reverse=True)
        return sessions

    def delete_session(self, session_id: str):
        session_path = self.sessions_path / f"{session_id}.json"
        if session_path.exists():
            session_path.unlink()
        else:
            raise ValueError(f"Session {session_id} not found")

    def add_message(self, role: str, content: str, **kwargs):
        self.history.append({"role": role, "content": content, **kwargs})
        if self.session:
            self.session["last_active"] = datetime.now(timezone.utc).isoformat()

    def get_history(self) -> list:
        return self.history

    def distilled_count(self) -> int:
        value = self.session.get("distilled_count", 0)
        return value if isinstance(value, int) else 0

    def set_distilled_count(self, count: int) -> None:
        self.session["distilled_count"] = count

    def get_new_messages(self, distilled_count: int) -> list[dict]:
        return self.history[distilled_count:]

    def clear_history(self):
        self.history = [{"role": "system", "content": self.build_system_message()}]
        self.set_distilled_count(len(self.history))
        self.session["token_count"] = 0
