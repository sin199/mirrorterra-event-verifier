"""Read-only report. Hashes exact bytes; does not sign or publish."""
import argparse, datetime, hashlib, json, sys
from pathlib import Path
from concordium import lookup
DOC_EXAMPLE = '14fe0aed941aa0a0be1118d7b7dd70bfca475310c531f1b5a179b336c075db65'
MAX_BYTES=1048576
def report(digest, expected=None, reader=lookup):
    if len(digest)!=32 or expected is not None and len(expected)!=32:
        raise ValueError('SHA-256 digest must contain 32 bytes')
    now=lambda: datetime.datetime.now(datetime.timezone.utc).isoformat()
    value={'network':'Concordium testnet','contract':'<2481,0>','method':'eSealing.getFile','sha256':digest.hex(),'matches_expected':digest==expected if expected is not None else None}
    if expected is not None and expected!=digest:
        return value|{'status':'mismatch','queried':False,'checked_at_utc':now()}
    try:
        chain=reader(digest)
        raw=bytes.fromhex(chain['return_hex'])
        if raw!=b'\x00' and not(len(raw)==41 and raw[0]==1):
            raise ValueError('Unexpected chain response')
        data={'status':'not_registered' if raw==b'\x00' else 'registered','queried':True,'checked_at_utc':now()}
        if data['status']=='registered':
            data['registrar_account_bytes_hex']=raw[9:41].hex()
            ms=int.from_bytes(raw[1:9],'little')
            data['registered_at_utc']=datetime.datetime.fromtimestamp(ms/1000,datetime.timezone.utc).isoformat()
        return value|data
    except Exception as exc:
        return value|{'status':'lookup_error','queried':True,'checked_at_utc':now(),'error_type':type(exc).__name__}
def for_file(path, expected=None, reader=lookup):
    with Path(path).open('rb') as f:
        payload=f.read(MAX_BYTES+1)
    if len(payload)>MAX_BYTES:raise ValueError('file exceeds 1 MiB')
    return report(hashlib.sha256(payload).digest(),expected,reader)
def main():
    p=argparse.ArgumentParser()
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--file');g.add_argument('--hash');g.add_argument('--docs-control',action='store_true')
    p.add_argument('--expected',help='Expected SHA-256 (64 hex characters)')
    a=p.parse_args(); expected=bytes.fromhex(a.expected) if a.expected else None
    r=for_file(a.file,expected) if a.file else report(bytes.fromhex(DOC_EXAMPLE if a.docs_control else a.hash),expected)
    print(json.dumps(r,indent=2))
    return 2 if r['status']=='lookup_error' else 1 if r['status']=='mismatch' else 0
if __name__=='__main__':sys.exit(main())
