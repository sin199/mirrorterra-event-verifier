from datetime import datetime
from unittest import TestCase,main
from pathlib import Path
from hashlib import sha256
from verify import report, for_file
root=Path(__file__).resolve().parent/'samples'
exact=root/'example-public-completion.json'
edit=root/'example-public-completion-edited.json'
ref=sha256(exact.read_bytes()).digest()
def none(h):return {'return_hex':'00'}
def cannot_read(h):raise TimeoutError('test')
def sealed(h):
    ms=1673526714750
    return {'return_hex':(b'\x01'+ms.to_bytes(8,'little')+bytes(32)).hex()}
class Test(TestCase):
    def test_good_bytes(self): self.assertEqual(ref.hex(),'36ea10ea387b47f6f86db681bafa60b8426254350c7b602f178a7449a9be0cbb')
    def test_one_byte_changed(self): self.assertEqual(sum(a!=b for a,b in zip(exact.read_bytes(),edit.read_bytes(),strict=True)),1)
    def test_edited_blocked_without_rpc(self):self.assertEqual(for_file(edit,ref,cannot_read)['status'],'mismatch')
    def test_unsealed(self):self.assertEqual(for_file(exact,ref,none)['status'],'not_registered')
    def test_network_error_not_absent(self):self.assertEqual(for_file(exact,ref,cannot_read)['status'],'lookup_error')
    def test_registration(self):
        r=report(ref,reader=sealed)
        self.assertEqual(r['status'],'registered')
        expected=datetime.fromisoformat('2023-01-12T12:31:54.750000+00:00')
        self.assertEqual(datetime.fromisoformat(r['registered_at_utc']),expected)
    def test_official_wire_order(self):
        actual='017e21f7a585010000f761affb26ea6bbd14e4c50e51984d6d059156fa86658126c5ca0b747d60ba00'
        r=report(ref,reader=lambda _: {'return_hex':actual})
        self.assertEqual(r['registered_at_utc'],'2023-01-12T12:31:54.750000+00:00')
        self.assertEqual(r['registrar_account_bytes_hex'],actual[18:])
    def test_bad_response(self):self.assertEqual(report(ref,reader=lambda _: {'return_hex':'01'})['status'],'lookup_error')
    def test_bad_digest(self):
        with self.assertRaises(ValueError):report(b'short',reader=none)
if __name__=='__main__':main()
