"""Read only, official Concordium testnet gRPC-Web. Does not sign or broadcast."""
import base64,hashlib,json,re,struct,sys,urllib.request
from pathlib import Path
G='https://grpc.testnet.concordium.com:20000/concordium.v2.Queries/'
def vi(n):
 assert n>=0
 b=bytearray()
 while n>=128:b.append(n%128+128);n//=128
 b.append(n)
 return bytes(b)
def f(i,b):return vi(i*8+2)+vi(len(b))+b
def fv(i,v):return vi(i*8)+vi(v)
def readvi(b,i):
 d=0;k=0
 while i<len(b) and k<70:
  x=b[i];i+=1;d|=(x&127)<<k
  if x<128:return d,i
  k+=7
 raise ValueError('invalid varint')
def parse(b):
 i=0;rows={}
 while i<len(b):
  k,i=readvi(b,i);t=k%8
  if t==2:
   n,i=readvi(b,i); assert i+n<=len(b); v=b[i:i+n];i+=n
  elif t==0:v,i=readvi(b,i)
  else:raise ValueError(f'unknown wire {t}')
  rows.setdefault(k//8,[]).append(v)
 return rows
def rpc(m,b):
 frame=struct.pack('>BI',0,len(b))+b
 req=urllib.request.Request(G+m,data=frame,headers={'Content-Type':'application/grpc-web+proto','Accept':'application/grpc-web+proto','X-Grpc-Web':'1','Origin':'https://esealing.testnet.concordium.com','User-Agent':'Mozilla/5.0'})
 with urllib.request.urlopen(req,timeout=12) as response:
  a=response.read();hdr=dict(response.headers.items())
  found=[];trail=[]
  while a:
   k,n=struct.unpack_from('>BI',a);assert 5+n<=len(a)
   if k==0:found.append(a[5:5+n])
   elif k==128:trail.append(a[5:5+n].decode('utf-8'))
   else:raise ValueError(f'unknown frame {k}')
   a=a[5+n:]
 assert len(found)==1 and any(re.search(r'(?im)^grpc-status: *0\s*$',t) for t in trail),[hdr,trail,len(found)]
 return found[0],hdr,trail
block=f(1,f(2,b'')); contract=fv(1,2481)
def lookup(d):
 assert len(d)==32
 body=block+f(3,contract)+f(4,b'')+f(5,f(1,b'eSealing.getFile'))+f(6,f(1,d))
 a,h,t=rpc('InvokeInstance',body)
 response=parse(a)
 if 2 in response:raise RuntimeError(response[2][0].hex())
 p=parse(response[1][0]); ret=p[1][0]
 assert ret==b'\x00' or (ret[:1]==b'\x01' and len(ret)==41),ret.hex()
 return dict(hash=d.hex(),registered=bool(ret[0]),return_hex=ret.hex(),headers=h,status=t)
def live():
 b,h,t=rpc('GetInstanceInfo',block+f(2,contract)); return dict(response_hex=b.hex(),headers=h,status=t)
if __name__=='__main__':
 if len(sys.argv)>2 and sys.argv[1]=='--file': x=hashlib.sha256(Path(sys.argv[2]).read_bytes()).digest()
 else:x=bytes.fromhex(sys.argv[1]) if len(sys.argv)>1 else bytes.fromhex('14fe0aed941aa0a0be1118d7b7dd70bfca475310c531f1b5a179b336c075db65')
 print(json.dumps(dict(instance=live(),digest=lookup(x)),indent=2))
