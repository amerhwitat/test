import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from core import base58, base58check, segwit, derive_addresses

def test_base58_leading_zero():
    assert base58(b'\x00\x00\x01').startswith('11')

def test_bech32_bip173_vector():
    assert segwit(bytes.fromhex('751e76e8199196d454941c45d1b3a323f1433bd6')) == 'bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t4'

def test_private_key_range_rejected_before_crypto_backend():
    try: derive_addresses('0'*64)
    except ValueError as exc: assert 'range' in str(exc)
    else: raise AssertionError('zero scalar must be rejected')

def test_base58check_prefix():
    assert base58check(0,bytes(20)).startswith('1')

def test_private_key_derivation_includes_compressed_uncompressed_and_segwit_forms():
    result=derive_addresses("0"*63+"1")
    assert result["compressed_p2pkh"]=="1BgGZ9tcN4rm9KBzDn7KprQz87SZ26SAMH"
    assert result["uncompressed_p2pkh"]=="1EHNa6Q4Jz2uvNExL497mE43ikXhwF6kZm"
    assert result["nested_segwit_p2sh_p2wpkh"].startswith("3")
    assert result["native_segwit_p2wpkh"].startswith("bc1q")
