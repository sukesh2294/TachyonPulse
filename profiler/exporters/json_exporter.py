
import json
import os
import platform
import sys
import time

def export_profile(samples, output_file="profile.json"):

    profile_data = {

        "session_id": f"session_{int(time.time())}",

        "process": {
            "pid": os.getpid(),
            "name": os.path.basename(sys.executable)
        },

        "metadata": {
            "python_version": platform.python_version(),
            "platform": platform.system()
        },

        "sampling": {
            "total_samples": len(samples)
        },

        "samples": samples
    }

    with open(output_file, "w", encoding="utf-8") as file:

        json.dump(
            profile_data,
            file,
            indent=4
        )

    return output_file