local def = ::Live <- {
    ID = "mod_live_console"
    Name = "Live Console"
    Version = "0.1.0"
    Server = null  // where to ask for commands besides this computer: LIVE_SERVER of the build
}

local mod = def.mh <- ::Hooks.register(def.ID, def.Version, def.Name);
::include("live_console/live");
mod.require("mod_msu >= 1.6.0", "stdlib >= 2.7");
mod.queue(">mod_msu", function () {
    ::Hooks.registerJS("ui/mods/live_console.js");
    def.msu <- ::MSU.Class.Mod(def.ID, def.Version, def.Name);

    // The page's side (ui/mods/live_console.js) polls live.py and hands Squirrel code to run()
    local Connection = class {
        JSHandle = null;

        function connect() {
            this.JSHandle = ::UI.connect("LiveConsole", this);
        }

        // Kept with the savegames, so Steam Cloud gives the player's machines one id; the page's first one wins
        function hello(_id) {
            local data = ::Live.msu.PersistentData;
            if (data.hasFile("client")) _id = data.readFile("client");
            else data.createFile("client", _id);
            return {id = _id, server = ::Live.Server};
        }

        function run(_code) {
            local fn = null;
            // An expression returns its value; statements fail to compile as one and run as they are
            try {
                fn = compilestring("return (" + _code + "\n)", "live");
            } catch (e) {}
            try {
                if (fn == null) fn = compilestring(_code, "live");
            } catch (e) {
                return {ok = false, error = "compile: " + e};
            }
            try {
                return {ok = true, value = this.repr(fn.call(::getroottable()))};
            } catch (e) {
                return {ok = false, error = "" + e};
            }
        }

        function repr(_v) {
            if (typeof _v == "string") return _v;
            local s = ::std.Debug.pp(_v, {width = 120, depth = 4});
            return s.len() > 0 && s[s.len() - 1] == '\n' ? s.slice(0, -1) : s;
        }
    };
    def.Connection <- Connection();
    ::MSU.UI.registerConnection(def.Connection);
});
