# Runs when the project opens in the editor. Watches jobs.json and builds or tests whatever is listed there.
import unreal, os, json, importlib
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); JOBS = os.path.join(PROJ, 'jobs.json')
_n = [0]; _last = [None]
def _watch(dt):
    _n[0] += 1
    if _n[0] < 120 or _n[0] % 30 or unreal.AssetRegistryHelpers.get_asset_registry().is_loading_assets(): return
    try:
        import tl_build
        if tl_build._run.get('h'): return
        with open(JOBS) as f: j = json.load(f)
        if j.get('id') == _last[0] or not j.get('jobs'): return
        _last[0] = j.get('id'); keep = tl_build._run; importlib.reload(tl_build); tl_build._run = keep; tl_build.start(j['jobs'])
    except Exception as e: unreal.log_warning('TLT watch: %s' % e)
if unreal.SystemLibrary.get_command_line().find('-game') < 0: _h = unreal.register_slate_post_tick_callback(_watch)
