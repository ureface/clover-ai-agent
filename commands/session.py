from agent.memory import Memory


TRIGGER = "/session"
DESCRIPTION = "Open, switch, or delete sessions"


def session_command(memory: Memory):
    sessions = memory.list_sessions()

    if not sessions:
        print("No sessions found.")
        return

    answer = input(
        "You want to open(o) or delete(d) session? (o/d): "
    ).strip()

    if answer.lower() == "o":
        sessions = memory.list_sessions()
        print("List of you're sessions:")
        for index, session in enumerate(sessions, 1):
            print(f"{index}. {session['name']}")

        try:
            print(f"{len(sessions)} session(s) found.")
            pick_session = int(input("Enter the number of the session you want to switch to: ")) - 1

            if pick_session == len(sessions):
                return

            if pick_session < 0 or pick_session >= len(sessions):
                raise ValueError("Invalide picked session. Pleas enter a valid number.")

            if memory.session:
                memory.save_session()
            new_session = sessions[pick_session]

            if new_session["session_id"] == memory.session.get("session_id"):
                print("Cannot switch to the current session.")
                return

            memory.switch_session(new_session['session_id'])
            print(f"Switched to session: {new_session['name']}")

        except ValueError as e:
            print(f"invalid input: {e}")
        return

    elif answer.lower() == "d":
        sessions = memory.list_sessions()
        print("List of you're sessions, which one you want to delete:")
        for index, session in enumerate(sessions, 1):
            print(f"{index}. {session['name']}")

        try:
            print(f"{len(sessions)} session(s) found.")
            pick_session_to_delete = int(input("Enter the number of the session you want to delete: ")) - 1

            if pick_session_to_delete < 0 or pick_session_to_delete >= len(sessions):
                raise ValueError("Invalide picked session. Pleas enter a valid number.")

            confirm_delete_session = input("Are you sure you want to delete this session? (y/n): ")

            if confirm_delete_session.lower() == "y":
                delete = sessions[pick_session_to_delete]

                if delete["session_id"] == memory.session.get("session_id"):
                    print("Cannot delete the current session.")
                    return

                print(f"\033[2;37mDeleting session: \"{delete['name']}\"\033[0m")
                memory.delete_session(delete['session_id'])
                print(f"Session: \"{delete['name']}\" successfully deleted.")
            else:
                print("Session deletion cancelled.")
                return

        except ValueError as e:
            print(f"invalid input: {e}")
        return
