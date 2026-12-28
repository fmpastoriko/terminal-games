import io
import os
import random
import stat
import tarfile
import zlib
from pathlib import Path, PurePosixPath

HOME = PurePosixPath("/home/player")

WORD_LIST = (
    "acorn anchor anvil apple apron arrow autumn badge bakery balcony bamboo banner "
    "barrel basket beacon bell blanket blossom bottle bridge bronze bucket butter button "
    "cabin camel candle canoe canvas canyon carpet castle cedar cellar chalk cherry "
    "chimney cider circus clover cobalt coffee comet compass copper coral cotton cradle "
    "crater cricket crystal curtain daisy desert diamond dolphin donkey dragon eagle ember "
    "engine falcon feather fennel ferry fiddle flute forest fossil fountain galaxy garden "
    "garlic ginger glacier goblet granite guitar hammer hammock harbor harvest hazel helmet "
    "heron honey island ivory jacket jasmine jungle kettle kitten ladder lagoon lantern "
    "lemon lizard lobster magnet mango maple marble meadow melon mirror monkey mosaic "
    "mountain needle nutmeg oasis olive onion orchard otter oyster paddle panther parrot "
    "pebble pepper piano pillow planet plum pocket puddle pumpkin quartz rabbit raven "
    "ribbon river rocket saddle salmon satin shadow silver sparrow spider sponge statue "
    "summit sunset tiger timber tulip tunnel turtle umbrella valley velvet violin walnut "
    "whistle willow window winter wizard yogurt zebra "
)
WORDS = WORD_LIST.split()


class World:
    def __init__(self, root: Path, seed: int, write: bool = True):
        self.root = root
        self.write = write
        self.rng = random.Random(seed)
        self.unused = self.rng.sample(WORDS, len(WORDS))

    def words(self, count: int) -> list[str]:
        return [self.unused.pop() for _ in range(count)]

    def text(self, lines: int = 1) -> str:
        return "".join(
            " ".join(self.rng.choices(WORDS, k=5)) + "\n" for _ in range(lines)
        )

    def path(self, name: str) -> Path:
        return self.root / name

    def folder(self, path: str) -> None:
        if self.write:
            self.path(path).mkdir(parents=True, exist_ok=True)

    def file(self, path: str, text: str | bytes = "", mode: int = 0o644) -> None:
        if self.write:
            target = self.path(path)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(as_bytes(text))
            target.chmod(mode)

    def link(self, path: str, target: str) -> None:
        if self.write:
            self.path(path).parent.mkdir(parents=True, exist_ok=True)
            self.path(path).symlink_to(target)

    def points_to(self, name: str) -> str:
        target = HOME / PurePosixPath(name).parent / os.readlink(self.path(name))
        return os.path.relpath(target, HOME)

    def archive(self, name: str) -> dict[str, bytes]:
        try:
            with tarfile.open(self.path(name)) as tar:
                return {
                    os.path.normpath(member.name): tar.extractfile(member).read()
                    for member in tar
                    if member.isfile()
                }
        except (tarfile.TarError, EOFError, zlib.error):
            return {}

    def tree(self, top: str, *widths: int) -> list[str]:
        folders = level = [top]
        for width in widths:
            level = [f"{parent}/{w}" for parent in level for w in self.words(width)]
            folders = folders + level
        for path in folders:
            self.folder(path)
        return folders

    def has(self, name: str, text: str | bytes) -> bool:
        path = self.path(name)
        data = as_bytes(text)
        info = path.lstat()
        return (
            stat.S_ISREG(info.st_mode)
            and info.st_size == len(data)
            and path.read_bytes() == data
        )

    def gone(self, name: str) -> bool:
        try:
            self.path(name).lstat()
        except FileNotFoundError:
            return True
        return False

    def is_folder(self, name: str) -> bool:
        return self.path(name).is_dir()

    def mode(self, name: str) -> int:
        return stat.S_IMODE(self.path(name).stat().st_mode)


def as_bytes(text: str | bytes) -> bytes:
    return text.encode() if isinstance(text, str) else text


def pack(files: dict[str, str], mode: int = 0o644) -> bytes:
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as tar:
        for name, text in files.items():
            info = tarfile.TarInfo(name)
            info.size = len(text.encode())
            info.mode = mode
            tar.addfile(info, io.BytesIO(text.encode()))
    return buffer.getvalue()


def clear(folder: Path) -> None:
    folders = [str(folder)]
    for path in folders:
        os.chmod(path, 0o700)
        for entry in list(os.scandir(path)):
            if entry.is_dir(follow_symlinks=False):
                folders.append(entry.path)
            else:
                os.unlink(entry.path)
    for path in reversed(folders[1:]):
        os.rmdir(path)
