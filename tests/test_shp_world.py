import os

import pytest

from terminal_games.shp.world import WORDS, World, clear


def test_word_list():
    assert len(WORDS) >= 60
    assert len(set(WORDS)) == len(WORDS)
    assert all(word.isascii() and word.isalpha() and word.islower() for word in WORDS)


def test_words_never_repeat_in_one_level(tmp_path):
    world = World(tmp_path, 1)
    words = world.words(40) + world.words(40)
    assert len(set(words)) == 80


def test_same_seed_gives_same_words(tmp_path):
    first, again, other = (World(tmp_path, seed) for seed in (1, 1, 2))
    words = first.words(5)
    assert again.words(5) == words
    assert other.words(5) != words


def test_file_and_folder(tmp_path):
    world = World(tmp_path, 1)
    world.file("a/b/c.sh", "hello\n", 0o750)
    world.folder("d/e")
    assert world.has("a/b/c.sh", "hello\n")
    assert world.mode("a/b/c.sh") == 0o750
    assert world.is_folder("d/e")


def test_tree_lists_every_folder(tmp_path):
    folders = World(tmp_path, 1).tree("top", 2, 3)
    assert len(folders) == 1 + 2 + 6
    assert all((tmp_path / folder).is_dir() for folder in folders)


def test_read_only_world_writes_nothing(tmp_path):
    world = World(tmp_path, 1, write=False)
    world.file("a/b.txt", "hello\n")
    world.folder("c")
    world.tree("top", 2)
    assert list(tmp_path.iterdir()) == []


def test_has_needs_a_real_file_with_the_same_text(tmp_path):
    world = World(tmp_path, 1)
    world.file("a.txt", "hello\n")
    world.path("link.txt").symlink_to("a.txt")
    os.mkfifo(world.path("pipe"))
    assert not world.has("a.txt", "other\n")
    assert not world.has("a.txt", "hello, this is longer\n")
    assert not world.has("link.txt", "hello\n")
    assert not world.has("pipe", "hello\n")


def test_gone_does_not_trust_a_locked_folder(tmp_path):
    world = World(tmp_path, 1)
    world.file("box/a.txt")
    assert world.gone("box/b.txt")
    assert not world.gone("box/a.txt")
    world.path("box").chmod(0)
    with pytest.raises(PermissionError):
        world.gone("box/a.txt")
    world.path("box").chmod(0o700)


def test_clear_with_very_deep_folders(tmp_path):
    deep = str(tmp_path)
    for _ in range(1100):
        deep += "/d"
        os.mkdir(deep)
    clear(tmp_path)
    assert os.listdir(tmp_path) == []


def test_clear(tmp_path):
    root = tmp_path / "world"
    target = tmp_path / "target"
    (root / "locked" / "deep").mkdir(parents=True)
    (root / "locked" / "deep" / "a.txt").write_text("a")
    (root / "-rf").write_text("dash")
    (root / "two words.txt").write_text("space")
    (root / ".hidden").write_text("hidden")
    target.mkdir()
    (target / "kept.txt").write_text("kept")
    (root / "programs").symlink_to("/usr/bin")
    (root / "linked").symlink_to(target)
    (root / "broken").symlink_to("nowhere")
    (root / "locked" / "deep").chmod(0)
    (root / "locked").chmod(0)
    programs = sorted(os.listdir("/usr/bin"))
    inode = root.stat().st_ino
    root.chmod(0)

    clear(root)

    assert os.listdir(root) == []
    assert root.stat().st_ino == inode
    assert sorted(os.listdir("/usr/bin")) == programs
    assert (target / "kept.txt").read_text() == "kept"
