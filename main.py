def dispatcher(steps):
    results = []
    for intent in steps:
        action = intent.get("action")
        params = intent.get("params", {})

        if action == "list_files":
            path = params.get("path", "")
            if permissions.check_path(path):
                results.append(system.list_files(path))
            else:
                results.append({"error": "Access denied"})

        elif action == "launch_app":
            app = params.get("app", "")
            if permissions.check_app(app):
                results.append(system.launch_app(app))
            else:
                results.append({"error": "Access denied"})

        elif action == "system_info":
            results.append(system.system_info())

        elif action == "clarify":
            results.append({"message": "Please clarify your request."})

        else:
            results.append({"error": f"Unknown command: {action}"})
    
    return results
