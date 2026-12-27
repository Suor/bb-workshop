import json

import live

BUILD = "// patches: mod_x 1.0-abc\n"


def state(run):
    fields = "", "", "", "", "0", "", "", "mod_x 2.0-def", "", run
    return {"ok": True, "value": "\t".join(fields)}


def announced(tmp_path, run):
    """What a watcher just started tells of the patches of a game's run"""
    log = tmp_path / "watch.log"
    log.write_text("")
    watch = live.Watch({"id": "x1"}, "")
    watch.state(watch.client("id"), state(run))
    return [line.split("\t")[1:] for line in log.read_text().splitlines() if "patch" in line]


def test_obsolete_patch_is_told_once_a_run(tmp_path, monkeypatch):
    for name, file in [("WATCH_LOG", "watch.log"), ("KNOWN", "known.json"),
                       ("NAMES", "clients.json"), ("NOTIFY", "notify.json")]:
        monkeypatch.setattr(live, name, str(tmp_path / file))
    monkeypatch.setattr(live, "PATCHES", str(tmp_path))
    monkeypatch.setattr(live, "wake", lambda queue: None)
    (tmp_path / "clients.json").write_text(json.dumps({"id": "x1"}))
    (tmp_path / "x1").mkdir()
    (tmp_path / "x1/fix.nut").write_text(BUILD)

    obsolete = [["patch obsolete", "fix: made for mod_x 1.0-abc, the game has 2.0-def"]]
    assert announced(tmp_path, "run1") == obsolete
    assert announced(tmp_path, "run1") == [], "the watcher restarted, not the game"
    assert announced(tmp_path, "run2") == obsolete
