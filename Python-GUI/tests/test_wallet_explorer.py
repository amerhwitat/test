import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pytest
from wallet_explorer import CHAINS, _valid_evm, _valid_btc, build_payment_request

def test_supported_evm_networks_have_unique_chain_ids():
    ids=[v["chain_id"] for v in CHAINS.values()]
    assert len(ids)==len(set(ids))
    assert {"Ethereum","Base","Arbitrum One","Optimism","Polygon"}.issubset(CHAINS)

def test_evm_address_validation():
    value="0x"+"a"*40
    assert _valid_evm(value)==value
    with pytest.raises(ValueError): _valid_evm("0x1234")

def test_bitcoin_address_validation():
    assert _valid_btc("1BoatSLRHtKNngkdXEeobR76b53LETtpyT")
    with pytest.raises(ValueError): _valid_btc("not-a-bitcoin-address")

def test_bitcoin_payment_uri():
    result=build_payment_request("Bitcoin","1BoatSLRHtKNngkdXEeobR76b53LETtpyT","0.001")
    assert result["wallet_uri"].startswith("bitcoin:1Boat")
    assert result["broadcast"] is False

def test_evm_payment_uri_is_chain_bound_and_unsigned():
    result=build_payment_request("Base","0x"+"b"*40,"0.25")
    assert "@8453" in result["wallet_uri"]
    assert "value=250000000000000000" in result["wallet_uri"]
    assert result["broadcast"] is False

@pytest.mark.parametrize("amount",["0","-1","NaN","Infinity","abc"])
def test_reject_invalid_payment_amounts(amount):
    with pytest.raises(ValueError):
        build_payment_request("Ethereum","0x"+"c"*40,amount)

def test_bnb_uses_native_rpc_without_fabricating_history(monkeypatch):
    import wallet_explorer
    monkeypatch.setattr(wallet_explorer, "_rpc", lambda endpoint, method, params: "0xde0b6b3a7640000")
    result=wallet_explorer.inspect_evm_address("BNB Smart Chain","0x"+"a"*40)
    assert result["balance"] == "1"
    assert result["history_available"] is False
    assert result["transactions"] == []
