import pytest

from skilllens import config


def test_env_file_is_read_and_real_variables_win(tmp_path, monkeypatch):
    env = tmp_path / ".env"
    env.write_text('# comment\nSKL_A="one"\nSKL_B=two\nnot a setting\n', encoding="utf-8")
    monkeypatch.delenv("SKL_A", raising=False)
    monkeypatch.setenv("SKL_B", "already set")
    config.load_env(env)
    assert config.require("SKL_A") == "one"
    assert config.require("SKL_B") == "already set"
    config.load_env(tmp_path / "missing.env")  # no file: nothing happens


def test_placeholder_key_is_refused(monkeypatch):
    monkeypatch.setenv("SKL_KEY", "your-key-here")
    with pytest.raises(SystemExit):
        config.require("SKL_KEY")
