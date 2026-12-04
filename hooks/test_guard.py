#!/usr/bin/env python3
"""Self-check for guard.py: python3 hooks/test_guard.py"""
import io, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import guard
from guard import reason

blocked = ["git push --force", "git push -f origin main", "git push origin +main", "cd x && git push -fu origin b",
           "git commit --no-verify -m x", "rm -rf /", "rm -rf ~/", "sudo rm -fr $HOME", "rm -r -f /*",
           "rm -rf " + os.path.expanduser("~"), "echo hi; rm -Rf ~", "cat ~/.ssh/id_ed25519", "cat .env", "grep x app/.env.local", "head server.pem",
           "echo $GITHUB_TOKEN", "printenv", "cat a | base64 ~/.aws/credentials",
           "sed -i 's/a/b/' f", "sed -i '' 's/a/b/' f", "sed -i.bak s/a/b/ f", "sed -ni 's/a/b/p' f", "sed --in-place s/a/b/ f", "cd x && sed -Ei s/a/b/ f"]
allowed = ["git push --force-with-lease", "git push -u origin main", "git commit -m 'git push --force'",
           "rm -rf ./build", "rm -rf ~/tmp/x", "rm -f /tmp/a", "echo --no-verify", "ls -la /", "cat README.md", "ssh-add -l", "cat .envrc.md", "echo hi",
           "sed -n '5,10p' f", "sed 's/a/b/' f", "sed -e 's/i/x/' f", "echo sed -i x"]
bad = [c for c in blocked if not reason(c)] + [c for c in allowed if reason(c)]
assert not bad, bad

def run_main(payload):
    old_in, old_out, old_err = sys.stdin, sys.stdout, sys.stderr
    sys.stdin, sys.stdout, sys.stderr = io.StringIO(json.dumps(payload)), io.StringIO(), io.StringIO()
    try:
        rc = guard.main()
        return rc, sys.stdout.getvalue(), sys.stderr.getvalue()
    finally:
        sys.stdin, sys.stdout, sys.stderr = old_in, old_out, old_err

assert run_main({"tool_input": {"command": "ls"}}) == (0, "", "")
rc, out, err = run_main({"tool_input": {"command": "git push --force"}})
assert rc == 2 and "guard:" in err and not out
assert run_main({"toolCall": {"name": "run_command", "args": {"CommandLine": "ls"}}}) == (0, "", "")
rc, out, err = run_main({"toolCall": {"name": "run_command", "args": {"CommandLine": "git push --force"}}})
assert rc == 0 and json.loads(out)["decision"] == "deny" and not err
print("guard ok")
