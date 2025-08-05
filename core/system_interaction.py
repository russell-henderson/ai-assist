import os
import subprocess
import psutil
import logging

class SystemInteraction:
    def list_files(self, path: str):
        try:
            return {"files": os.listdir(path)}
        except Exception as e:
            logging.error(f"Error listing files: {e}")
            return {"error": str(e)}

    def launch_app(self, app_name: str):
        try:
            subprocess.Popen(app_name)
            return {"status": f"Launched {app_name}"}
        except Exception as e:
            logging.error(f"Error launching app: {e}")
            return {"error": str(e)}

    def system_info(self):
        return {
            "cpu_percent": psutil.cpu_percent(),
            "memory_percent": psutil.virtual_memory().percent,
            "uptime_seconds": int(psutil.boot_time())
        }
