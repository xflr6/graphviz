import os

import pytest

import graphviz


def test_saves_source_from_file(tmp_path, src='graph spam { spam }'):
    path = tmp_path / 'spam.gv'
    path.write_text(src)
    stat_before = path.stat()

    source = graphviz.Source.from_file(path)
    source.save()

    assert path.stat().st_mtime == stat_before.st_mtime, 'file not overwritten'
    assert path.read_text() == src, 'file contents unchanged'
    assert ''.join(source) == f'{src}\n', 'src with final newline'


@pytest.mark.parametrize('skip_existing', [True, False])
def test_source_save_explicit_skip_existing(tmp_path, skip_existing):
    path = tmp_path / 'target.gv'
    path.write_text('graph existing {}\n')
    source = graphviz.Source('graph replacement {}', filename=path)

    assert source.save(skip_existing=skip_existing) == os.fspath(path)
    expected = 'graph existing {}\n' if skip_existing else source.source
    assert path.read_text() == expected


@pytest.mark.parametrize('use_directory', [False, True])
def test_source_save_from_file_to_existing_target(tmp_path, use_directory):
    original = tmp_path / 'original.gv'
    original.write_text('graph original {}')
    source = graphviz.Source.from_file(original.name, directory=tmp_path)
    if use_directory:
        other_dir = tmp_path / 'other'
        other_dir.mkdir()
        target = other_dir / original.name
        kwargs = {'directory': other_dir}
    else:
        target = tmp_path / 'target.gv'
        kwargs = {'filename': target.name}
    target.write_text('graph other {}\n')

    assert source.save(**kwargs) == os.fspath(target)
    assert target.read_text() == 'graph original {}\n'
    assert original.read_text() == 'graph original {}'


def test_source_save_after_original_removed(tmp_path):
    path = tmp_path / 'original.gv'
    path.write_text('graph original {}')
    source = graphviz.Source.from_file(path)
    path.unlink()

    assert source.save() == os.fspath(path)
    assert path.read_text() == 'graph original {}\n'
