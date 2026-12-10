"""Runs every page of app.py with a fake 'streamlit' (the real one is not needed) to catch Python errors."""
import sys, types, contextlib
from pathlib import Path
APP = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(APP))

CURRENT = {}

class Ctx:
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def __getattr__(self, n):
        f = getattr(CURRENT.get('st'), n, None)   # column/tab/expander objects behave like st itself
        return f if callable(f) else (lambda *a, **k: Ctx())
    def __call__(self, *a, **k): return Ctx()
    def __iter__(self): return iter([Ctx(), Ctx()])
    def __getitem__(self, i): return Ctx()
    def __bool__(self): return True

class State(dict):
    __getattr__ = dict.get
    def setdefault(self, k, v): return dict.setdefault(self, k, v)

def make_st(page, click):
    st = types.ModuleType("streamlit"); calls = []
    st.session_state = State({"page": page})
    st.rerun = lambda: None
    st.cache_resource = lambda f: f
    def columns(spec, **k): return [Ctx() for _ in range(spec if isinstance(spec, int) else len(spec))]
    def tabs(names): return [Ctx() for _ in names]
    st.columns, st.tabs = columns, tabs
    st.radio = lambda *a, **k: page
    st.button = lambda *a, key=None, **k: False if (key or "").startswith("nav_") else click
    st.number_input = lambda label, value=0.0, **k: value
    st.slider = lambda label, lo, hi, v, *a, **k: v
    for n in ["sidebar", "column_config"]: setattr(st, n, Ctx())
    for n in ["expander", "form", "container"]: setattr(st, n, lambda *a, **k: Ctx())
    for n in ["set_page_config","markdown","title","caption","header","subheader","write","info","warning","dataframe",
              "line_chart","bar_chart","scatter_chart","metric","download_button","error","success"]:
        setattr(st, n, lambda *a, _n=n, **k: calls.append(_n))
    CURRENT['st'] = st
    return st, calls

for page in ["Dashboard", "Analyze", "Patterns", "Clusters", "History", "About"]:
    for click in ([False, True] if page == "Analyze" else [False]):
        st, calls = make_st(page, click)
        sys.modules["streamlit"] = st
        sys.modules.pop("engine", None)
        src = (APP / "app.py").read_text(encoding="utf-8")
        g = {"__name__": "__main__"}
        if page == "History":      # history page after one analysis
            st2, _ = make_st("Analyze", True); sys.modules["streamlit"] = st2
            exec(compile(src, "app.py", "exec"), {"__name__": "__main__"})
            st.session_state = st2.session_state; st.session_state["page"] = "History"; sys.modules["streamlit"] = st
        exec(compile(src, "app.py", "exec"), g)
        print("ok ", page, "(button pressed)" if click else "", f"- {len(calls)} widgets")
print("SMOKE TEST PASSED")
