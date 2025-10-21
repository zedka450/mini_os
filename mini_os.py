import sys
import shlex

#!/usr/bin/env python3
# mini_os.py
# Petit OS simulé en Python — interface en ligne de commande.
# Usage: python mini_os.py


class MiniOS:
    def __init__(self):
        self.fs = {
            "/README.txt": "Mini OS Python\nCommands: help ls cat edit run touch rm mkdir rmdir cd pwd exit\n",
            "/hello.py": "for i in range(3):\n    print('Hello from mini OS', i)\n",
        }
        self.cwd = "/"
        self.running = True

    # FS helpers
    def _abs(self, path):
        if not path:
            return self.cwd
        if path.startswith("/"):
            p = path
        else:
            p = (self.cwd.rstrip("/") + "/" + path).replace("//", "/")
        # normalize
        parts = []
        for part in p.split("/"):
            if part == "" or part == ".":
                continue
            if part == "..":
                if parts:
                    parts.pop()
            else:
                parts.append(part)
        return "/" + "/".join(parts) if parts else "/"

    def list_dir(self, path):
        path = self._abs(path)
        if path != "/" and path not in self.fs:
            # check if directory implied by files
            pass
        files = set()
        prefix = path if path.endswith("/") else path + "/"
        for p in self.fs:
            if p == path:
                files.add(p.split("/")[-1])
            elif p.startswith(prefix):
                rest = p[len(prefix):].split("/")[0]
                files.add(rest)
        return sorted(files)

    def is_file(self, path):
        return self._abs(path) in self.fs

    def read_file(self, path):
        p = self._abs(path)
        return self.fs.get(p)

    def write_file(self, path, content):
        p = self._abs(path)
        self.fs[p] = content

    def remove_file(self, path):
        p = self._abs(path)
        if p in self.fs:
            del self.fs[p]
            return True
        return False

    # Commands
    def cmd_help(self, args):
        print("Commands:")
        print("  help                 show this help")
        print("  ls [path]            list files")
        print("  cat <file>           show file content")
        print("  edit <file>          edit file (end with a single '.' line)")
        print("  run <file>           run Python file (restricted builtins)")
        print("  touch <file>         create empty file")
        print("  rm <file>            remove file")
        print("  pwd                  show current directory")
        print("  cd <path>            change directory")
        print("  mkdir <path>         create empty file as dir marker (optional)")
        print("  exit                 quit")

    def cmd_ls(self, args):
        path = args[0] if args else self.cwd
        items = self.list_dir(path)
        for it in items:
            print(it)

    def cmd_cat(self, args):
        if not args:
            print("Usage: cat <file>")
            return
        content = self.read_file(args[0])
        if content is None:
            print("File not found.")
        else:
            print(content.rstrip("\n"))

    def cmd_edit(self, args):
        if not args:
            print("Usage: edit <file>")
            return
        path = self._abs(args[0])
        print("Enter lines. End with a single '.' on a line.")
        lines = []
        try:
            while True:
                line = input()
                if line == ".":
                    break
                lines.append(line)
        except KeyboardInterrupt:
            print("\nEdit cancelled.")
            return
        self.write_file(path, "\n".join(lines) + "\n")
        print("Saved", path)

    def cmd_run(self, args):
        if not args:
            print("Usage: run <file>")
            return
        code = self.read_file(args[0])
        if code is None:
            print("File not found.")
            return
        # restricted environment
        safe_builtins = {
            "print": print,
            "len": len,
            "range": range,
            "int": int,
            "str": str,
            "float": float,
            "bool": bool,
            "list": list,
            "dict": dict,
        }
        globals_dict = {"__builtins__": safe_builtins}
        locals_dict = {}
        try:
            exec(code, globals_dict, locals_dict)
        except Exception as e:
            print("Error during execution:", e)

    def cmd_touch(self, args):
        if not args:
            print("Usage: touch <file>")
            return
        self.write_file(args[0], "")
        print("Created", self._abs(args[0]))

    def cmd_rm(self, args):
        if not args:
            print("Usage: rm <file>")
            return
        ok = self.remove_file(args[0])
        print("Removed" if ok else "Not found")

    def cmd_pwd(self, args):
        print(self.cwd)

    def cmd_cd(self, args):
        if not args:
            self.cwd = "/"
            return
        new = self._abs(args[0])
        # allow change if directory exists (or root)
        if new == "/" or any(p.startswith(new + "/") or p == new for p in self.fs):
            self.cwd = new
        else:
            print("No such directory")

    def cmd_mkdir(self, args):
        if not args:
            print("Usage: mkdir <path>")
            return
        # no real directories; create a zero-length marker file
        path = self._abs(args[0])
        if path.endswith("/"):
            path = path.rstrip("/")
        self.write_file(path + "/.dir", "")
        print("Created dir", path)

    def cmd_exit(self, args):
        print("Bye.")
        self.running = False

    def dispatch(self, line):
        if not line.strip():
            return
        try:
            parts = shlex.split(line)
        except ValueError:
            parts = line.split()
        cmd = parts[0]
        args = parts[1:]
        mapping = {
            "help": self.cmd_help,
            "ls": self.cmd_ls,
            "cat": self.cmd_cat,
            "edit": self.cmd_edit,
            "run": self.cmd_run,
            "touch": self.cmd_touch,
            "rm": self.cmd_rm,
            "pwd": self.cmd_pwd,
            "cd": self.cmd_cd,
            "mkdir": self.cmd_mkdir,
            "exit": self.cmd_exit,
            "quit": self.cmd_exit,
        }
        fn = mapping.get(cmd)
        if fn:
            fn(args)
        else:
            print("Unknown command:", cmd)

    def repl(self):
        print("Mini OS — tapez 'help' pour la liste des commandes.")
        while self.running:
            try:
                prompt = (self.cwd if self.cwd != "/" else "/") + " $ "
                line = input(prompt)
            except EOFError:
                print()
                break
            except KeyboardInterrupt:
                print()
                continue
            self.dispatch(line)

def main():
    osys = MiniOS()
    # copy initial files into cwd root
    osys.repl()

if __name__ == "__main__":
    main()