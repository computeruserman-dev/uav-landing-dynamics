"""Read two stored members from the published DR-Train archive by byte range."""
import csv
import hashlib
import io
from pathlib import Path
import struct
import subprocess
import sys
import zlib

import numpy as np
from scipy.io import loadmat
from scipy.signal import butter, sosfiltfilt, welch

URL = 'https://zenodo.org/api/records/5816232/files/data_files.zip/content'
PARTS = [('84596468872-84597466019','b95dd4abdff5d11ecf53be571bb72001f8fffa69b1252674864162e5de52bf9d',
          'LRV4313/accelerometer_data/10005_20160421_1_2_6_2_5.mat','save_var'),
         ('138771484575-138771486500','23a12f37c0828d17f40c61ffbcf3734182697f09dfa78f40bba5a461e19fa886',
          'LRV4313/gps_data/10001_20160421_1_2_6_2gps.mat','save_var_gps')]


def member(span, sha, name, var, folder):
    data = ((folder/(span+'.part')).read_bytes() if folder else
            subprocess.check_output(['curl','-fsSL','--max-filesize','1200000','--range',span,URL]))
    assert hashlib.sha256(data).hexdigest()==sha
    magic,_,flags,codec,_,_,crc,n,_,size,extra = struct.unpack_from('<4s5H3I2H', data)
    assert magic==b'PK\x03\x04' and not (flags or codec) and data[30:30+size].decode()==name
    offset = 30+size+extra
    payload = data[offset:offset+n]
    assert zlib.crc32(payload)==crc
    return loadmat(io.BytesIO(payload))[var]


def diagnostics(folder):
    x,gps = [member(*p,folder) for p in PARTS]
    assert np.isfinite(x).all() and np.isfinite(gps).all() and gps.shape==(71,5)
    seconds = np.diff(gps[:,4])*86400
    assert np.max(abs(seconds-1))<.001
    lon,lat = np.radians(gps[:,:2]).T
    speed = 6371000*np.hypot(np.diff(lon)*np.cos(lat.mean()),np.diff(lat))/seconds
    print('GPS median m/s', np.median(speed))
    for hz in (1600,2048):
        y = x[:,0]-np.mean(x)
        f = butter(4,[.5,3],btype='bandpass',fs=hz,output='sos')
        z = sosfiltfilt(f,y)[10*hz:-10*hz]
        freq,p = welch(z,fs=hz,nperseg=8*hz)
        yield dict(clock_Hz=hz,n_raw=len(x),gps_span_s=seconds.sum(),
                   median_speed_m_s=np.median(speed),duration_s=(len(y)-1)/hz,
                   rms_native=np.mean(z*z)**.5,abs_peak_native=max(abs(z)),
                   psd_peak_Hz=freq[p.argmax()],psd_max_native2_Hz=p.max())


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    rows=list(diagnostics(Path(sys.argv[2]) if len(sys.argv)>2 else None))
    with Path(sys.argv[1]).open('x',newline='') as out:
        table=csv.DictWriter(out,rows[0],lineterminator='\n')
        table.writeheader()
        table.writerows(rows)
