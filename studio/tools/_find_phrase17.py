from studio.services.project_store import load_project

p = load_project()
for x in p["phrases"]:
    n = int(x.get("n") or 0)
    if n in {16, 17, 18, 33, 120} or "albero glielo" in (x.get("text") or ""):
        print(n, repr(x.get("text")), "|", x.get("source"))
