# Keep resource IDs and the original resource table. Append one bound service.
def u32(i):return struct.unpack_from('<I',m,i)[0]
end=8+u32(12);offsets=list(struct.unpack_from('<%dI'%cnt,m,36));data=m[pos:end]
strings=[data[i+2:i+2+2*struct.unpack_from('<H',data,i)[0]].decode('utf-16le') for i in offsets]
def idx(value):
 if value not in strings:
  offsets.append(len(data));strings.append(value);data.extend(struct.pack('<H',len(value))+value.encode('utf-16le')+b'\0\0')
 return strings.index(value)
ns=idx('http://schemas.android.com/apk/res/android');none=0xffffffff
def attr(key,value):
 t,v=(18,none) if value is True else (3,idx(value))
 return struct.pack('<IIIHBBI',ns,idx(key),v if t==3 else none,8,0,t,v)
def tag(name,attrs,children=b''):
 body=struct.pack('<IIII',369,none,none,idx(name))
 return struct.pack('<HHI',258,16,36+20*len(attrs))+body+struct.pack('<6H',20,20,len(attrs),0,0,0)+b''.join(attrs)+children+struct.pack('<HHI',259,16,24)+body
service=tag('service',[attr('name','port.Navigation'),attr('permission','android.permission.BIND_ACCESSIBILITY_SERVICE'),attr('exported',True)],tag('intent-filter',[],tag('action',[attr('name','android.accessibilityservice.AccessibilityService')])))
i=end
while i<len(m) and not (u32(i)==0x100103 and u32(i+20)==idx('application')):i+=u32(i+4)
assert i<len(m);m[i:i]=service
data.extend(b'\0'*(-len(data)%4));start=28+4*len(strings)
m[36:end]=struct.pack('<%dI'%len(strings),*offsets)+data
for i,v in [(4,len(m)),(12,start+len(data)),(16,len(strings)),(28,start)]:struct.pack_into('<I',m,i,v)
