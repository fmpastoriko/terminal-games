from pathlib import Path

SHELL = Path(__file__).resolve().parent / "shell"
INTERACTIVE = ["bash", "--rcfile", "/run/game/shell/rc", "-i"]

OPTIONS = (
    "--unshare-all --die-with-parent --uid 1000 --gid 1000 --hostname puzzles --clearenv "
    "--setenv PATH /usr/bin --setenv HOME /home/player --setenv USER player "
    "--setenv TERM xterm-256color --setenv LANG C.UTF-8 "
    "--ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/bin /sbin "
    "--symlink usr/lib /lib --symlink usr/lib /lib64 "
    "--proc /proc --dev /dev --tmpfs /tmp "
)


def command(save: Path, shell: list[str] = INTERACTIVE) -> list[str]:
    return [
        "bwrap",
        *OPTIONS.split(),
        *("--ro-bind", str(SHELL / "etc"), "/etc"),
        *("--bind", str(save / "world"), "/home/player"),
        *("--ro-bind", str(SHELL), "/run/game/shell"),
        *("--ro-bind", str(save / "run"), "/run/game/run"),
        *("--chdir", "/home/player"),
        *shell,
    ]
