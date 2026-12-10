#!/usr/bin/env python3
"""Reproduce the original 0001 package icons using only the standard library."""
import struct
import zlib
from pathlib import Path

def chunk(k,d):
    return struct.pack('>I',len(d))+k+d+struct.pack('>I',zlib.crc32(k+d)&0xffffffff)

def icon(size):
    rows=[]
    for y in range(size):
        row=bytearray([0])
        for x in range(size):
            u,v=x/size,y/size
            c=(0,0,0,0)
            if (u-.5)**2+(v-.5)**2<.22: c=(31,38,48,255)
            if (u-.32)**2+(v-.53)**2<.025 or (u-.48)**2+(v-.39)**2<.043 or (u-.66)**2+(v-.51)**2<.031 or (.31<u<.69 and .50<v<.67): c=(255,139,35,255)
            if .28<u<.72 and abs(v-.57)<.025: c=(255,255,255,255)
            row.extend(c)
        rows.append(row)
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',size,size,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(rows)))+chunk(b'IEND',b'')

if __name__ == "__main__":
    out=Path(__file__).resolve().parents[1]/"packaging/icons"
    out.mkdir(parents=True,exist_ok=True)
    for size,name in [(64,"PACKAGE_ICON.PNG"),(256,"PACKAGE_ICON_256.PNG")]:
        (out/name).write_bytes(icon(size))
