import pytest
from scripts.demo_data import generate

@pytest.fixture(scope='session', autouse=True)
def synthetic_sources(tmp_path_factory):
    """Use isolated synthetic sources; never modify real source files."""
    root = tmp_path_factory.mktemp('neoretail')
    generate(root)
    with pytest.MonkeyPatch.context() as mp:
        mp.chdir(root)
        yield
