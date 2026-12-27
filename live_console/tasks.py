import json

import config

SOURCES = ["live_console", "scripts", "ui"]


# Only an installed build knows the address, a release never does
def extra_files():
    server = config.value("LIVE_SERVER")
    return {"scripts/!mods_preload/zz_live_server.nut":
            f"::Live.Server = {json.dumps(server)};\n"} if server else {}
