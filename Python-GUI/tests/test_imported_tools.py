import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from imported_tools import address_to_scriptpubkey,HISTORICAL_PERIODS
def test_p2pkh_scriptpubkey_vector():
 assert address_to_scriptpubkey("1BoatSLRHtKNngkdXEeobR76b53LETtpyT")=="76a9147680adec8eabcabac676be9e83854ade0bd22cdb88ac"
def test_historical_periods_preserved():
 assert HISTORICAL_PERIODS[0]["name"]=="Paleolithic" and any(p["key"]=="early_islamic" for p in HISTORICAL_PERIODS)
def test_invalid_address_rejected():
 try:address_to_scriptpubkey("not-a-bitcoin-address")
 except ValueError:return
 raise AssertionError("invalid address accepted")
