import pytest
from pydantic import BaseModel, ValidationError

from eth_pydantic_types.bip122 import Bip122Uri, Bip122UriType

GENESIS_HASH = "d4e56740f876aef8c010b86a40d5f56745a118d0906a34e69aec8c0db1cb8fa3"
BLOCK_HASH = "752820c0ad7abc1200f9ad42c4adc6fbb4bd44b5bed4667990e64565102c1ba6"
EXAMPLE = f"blockchain://{GENESIS_HASH}/block/{BLOCK_HASH}"


class Model(BaseModel):
    uri: Bip122Uri


def test_parsed():
    # NOTE: This won't work in the model itself because
    #   it turns to `str` after validation, much like URL pydantic classes.
    uri = Bip122Uri(EXAMPLE)
    assert uri == EXAMPLE
    assert uri.uri_type == Bip122UriType.BLOCK
    assert uri.chain == f"0x{GENESIS_HASH}"
    assert uri.hash == f"0x{BLOCK_HASH}"


@pytest.mark.parametrize(
    "uri",
    (
        "foo",
        f"blockchain://foo/block/{BLOCK_HASH}",
        f"blockchain://{GENESIS_HASH}/block/foo",
        f"blockchain://{GENESIS_HASH}/tx/foo",
        5,
    ),
)
def test_invalid_bip122(uri):
    with pytest.raises(ValidationError):
        Model(uri=uri)


def test_schema():
    actual = Model.model_json_schema()
    prop = actual["properties"]["uri"]
    assert prop["type"] == "string"
    assert prop["title"] == "Uri"
    assert prop["examples"] == [EXAMPLE]
    assert prop["pattern"] == "^blockchain://[0-9a-f]{64}/block/[0-9a-f]{64}$"


def test_parse_rejects_missing_or_repeated_prefix():
    h1 = "d4e56740f876aef8c010b86a40d5f56745a118d0906a34e69aec8c0db1cb8fa3"
    h2 = "752820c0ad7abc1200f9ad42c4adc6fbb4bd44b5bed4667990e64565102c1ba6"
    with pytest.raises(ValueError):
        Bip122Uri.parse(f"{h1}/block/{h2}")
    with pytest.raises(ValueError):
        Bip122Uri.parse(f"blockchain://blockchain://{h1}/block/{h2}")
