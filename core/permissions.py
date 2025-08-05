import logging

class Permissions:
    def __init__(self, config):
        self.allowed_paths = config["allowed_paths"]
        self.denied_paths = config["denied_paths"]
        self.allowed_apps = config["allowed_apps"]

    def check_path(self, path):
        if any(path.startswith(dp) for dp in self.denied_paths):
            logging.warning(f"Access denied to {path}")
            return False
        return any(path.startswith(ap) for ap in self.allowed_paths)

    def check_app(self, app):
        return app in self.allowed_apps
