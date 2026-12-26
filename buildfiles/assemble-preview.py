"""Repair Godot 4.9-dev1 Android binary XML types and add the updater DEX."""
import re
import struct
import sys
import zipfile
from pathlib import Path

PACKAGE = 'com.sync30.velumi.preview49'
def repair_manifest(blob):
    b = bytearray(blob)
    u16=lambda at:struct.unpack_from('<H',b,at)[0]
    u32=lambda at:struct.unpack_from('<I',b,at)[0]
    if u16(0)!=3 or u32(4)!=len(b):
        raise ValueError('Not a complete Android binary XML document')
    p=8
    strings=[]
    spans=[]
    map_offset=None
    map_ids=None
    version_index=None
    providers={}
    fixes=0
    while p<len(b):
        kind,header,length=u16(p),u16(p+2),u32(p+4)
        if length<header or p+length>len(b):
            raise ValueError('Malformed Android XML chunk')
        if kind==1:
            count,style,flags,start,styleoff=struct.unpack_from('<5I',b,p+8)
            for i in range(count):
                q=p+start+u32(p+header+4*i)
                if flags&0x100:
                    def getlen(q):
                        n=b[q];q+=1
                        if n&128:n=((n&127)<<8)|b[q];q+=1
                        return n,q
                    _,q=getlen(q); n,q=getlen(q)
                    enc='utf-8'
                else:
                    n=u16(q);q+=2
                    if n&0x8000:n=((n&0x7fff)<<16)|u16(q);q+=2
                    n*=2
                    enc='utf-16le'
                strings.append(bytes(b[q:q+n]).decode(enc))
                spans.append((q,n,enc))
        elif kind==0x180:
            map_offset=p
            map_ids=list(struct.unpack_from('<'+'I'*((length-header)//4),b,p+header))
        elif kind==0x102:
            element=strings[u32(p+20)]
            start,attr_size,n=struct.unpack_from('<HHH',b,p+24)
            attrs={}
            for i in range(n):
                a=p+16+start+i*attr_size
                ns,name,raw,sz,res0,typ,data=struct.unpack_from('<IIIHBBI',b,a)
                attrs[strings[name]]=(a,name,raw,typ,data)
            if element=='provider' and 'authorities' in attrs and 'name' in attrs:
                providers[strings[attrs['name'][4]]]=attrs['authorities'][4]
            if element=='uses-feature' and 'name' in attrs:
                feature=strings[attrs['name'][4]]
                if feature in ('android.hardware.vulkan.level','android.hardware.vulkan.version'):
                    for attr,new_type in (('required',0x12),('version',0x10)):
                        if attr not in attrs: raise ValueError('Missing Vulkan '+attr)
                        a,name,raw,typ,data=attrs[attr]
                        if attr=='version':version_index=name
                        if typ==3:
                            val=strings[data]
                            if attr=='required':
                                if val not in ('true','false'):raise ValueError('Unexpected boolean')
                                data=0xffffffff if val=='true' else 0
                            else:
                                data=int(val,0)
                            struct.pack_into('<I',b,a+8,0xffffffff)
                            struct.pack_into('<HBBI',b,a+12,8,0,new_type,data)
                            fixes+=1
                        elif typ not in (0x10,0x11,0x12):raise ValueError('Unexpected attribute type')
        p+=length

    # Godot substitutes identical authorities for two distinct providers.
    file_name='androidx.core.content.FileProvider'
    startup_name='androidx.startup.InitializationProvider'
    fp,sp=providers[file_name],providers[startup_name]
    if strings[fp]!=PACKAGE+'.fileprovider':raise ValueError('Unexpected FileProvider authority')
    if strings[sp]==strings[fp]:
        if sp==fp:raise ValueError('Shared provider string cannot be repaired without pool append')
        q,n,enc=spans[sp]
        new=(PACKAGE+'.startup.init').encode(enc)
        if len(new)!=n:raise ValueError('Authority length changed')
        b[q:q+n]=new
    elif strings[sp]!=PACKAGE+'.startup.init':
        # Correct unique startup authority in later templates is fine.
        if not strings[sp].startswith(PACKAGE+'.'):raise ValueError('Unexpected Startup authority')

    # The exporter adds android:version without its framework ID mapping.
    if version_index is not None:
        if map_offset is None:raise ValueError('Resource map absent')
        old_len=u32(map_offset+4)
        if len(map_ids)<=version_index:map_ids.extend([0]*(version_index+1-len(map_ids)))
        if map_ids[version_index] not in (0,0x01010519):raise ValueError('Resource mapping conflict')
        map_ids[version_index]=0x01010519
        chunk=struct.pack('<HHI',0x180,8,8+4*len(map_ids))+struct.pack('<'+'I'*len(map_ids),*map_ids)
        b[map_offset:map_offset+old_len]=chunk
        struct.pack_into('<I',b,4,len(b))
    print('Manifest repaired:',fixes,'Vulkan attribute types; providers distinct.')
    return bytes(b)

if __name__=='__main__':
    src,dex,dst=map(Path,sys.argv[1:])
    assert dex.read_bytes()[:4]==b'dex\n'
    with zipfile.ZipFile(src) as original, zipfile.ZipFile(dst,'w') as package:
        indices=[int(m[1] or '1') for f in original.namelist() if (m:=re.fullmatch(r'classes(\d*)\.dex',f))]
        next_dex=f'classes{max(indices,default=1)+1}.dex'
        for info in original.infolist():
            if info.filename.startswith('META-INF/') and info.filename.upper().endswith(('.RSA','.DSA','.SF','.EC','.MF')):continue
            data=original.read(info)
            if info.filename=='AndroidManifest.xml':data=repair_manifest(data)
            info.extra=b''
            package.writestr(info,data)
        package.write(dex,next_dex,compress_type=zipfile.ZIP_DEFLATED)
