import sys, os, re, json
lane = sys.argv[1]
root = r"C:\Projects\Agent_Workspace\E12 & SUNF-VNMCE_Workspace\source"
files = json.load(open(os.path.join(lane, "_work", "files.json"), encoding="utf-8"))
cmd = sys.argv[2]
if cmd == "stats":
    for i, f in enumerate(files):
        p = os.path.join(root, f)
        b = open(p, "rb").read()
        t = b.decode("utf-8", errors="replace")
        print(i, "bytes", len(b), "lf", t.count("\n"), "crlf", t.count("\r\n"), "chars", len(t), "headings", None)
elif cmd == "read":
    idx = int(sys.argv[3]); a = int(sys.argv[4]); z = int(sys.argv[5])
    lines = open(os.path.join(root, files[idx]), encoding="utf-8", errors="replace").read().split("\n")
    for n in range(max(1,a), min(z, len(lines))+1):
        s = lines[n-1]
        if len(s) > 1500: s = s[:1500] + " …[TRUNC]"
        print(f"{n}| {s}")
elif cmd == "grep":
    idx = int(sys.argv[3]); pat = sys.argv[4]
    ctx = int(sys.argv[6]) if len(sys.argv) > 6 else 0
    lim = int(sys.argv[7]) if len(sys.argv) > 7 else 80
    lines = open(os.path.join(root, files[idx]), encoding="utf-8", errors="replace").read().split("\n")
    rx = re.compile(pat)
    c = 0
    for n, s in enumerate(lines):
        if rx.search(s):
            print(f"{n+1}: {s[:600]}")
            c += 1
            if c >= lim: print("...[limit]"); break
