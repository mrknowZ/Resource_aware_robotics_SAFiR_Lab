import sys, time, rclpy
from rclpy.qos import qos_profile_sensor_data
from nmea_msgs.msg import Sentence
from sensor_msgs.msg import NavSatFix
dur=float(sys.argv[1]) if len(sys.argv)>1 else 15
rclpy.init(); n=rclpy.create_node('gps_peek_readonly')
buf=''; good=[]; fixes=[]
def cs_ok(s):
    if '*' not in s: return False
    body,c=s[1:].split('*',1); x=0
    for ch in body: x^=ord(ch)
    return c[:2].upper()==f'{x:02X}'
def on_s(m):
    global buf
    buf+=m.sentence
    while True:
        i=buf.find('$')
        if i<0: buf=''; return
        j=buf.find('$',i+1); k=buf.find('*',i)
        if k<0 or k+3>len(buf): buf=buf[i:]; return
        s=buf[i:k+3]
        if j!=-1 and j<k: buf=buf[j:]; continue
        buf=buf[k+3:]
        if cs_ok(s): good.append((time.time(),s))
n.create_subscription(Sentence,'/j100_0751/sensors/gps_0/nmea_sentence',on_s,qos_profile_sensor_data)
n.create_subscription(Sentence,'/j100_0751/sensors/gps_0/nmea_sentence',on_s,10) if False else None
n.create_subscription(NavSatFix,'/j100_0751/sensors/gps_0/fix',lambda m:fixes.append(m),qos_profile_sensor_data)
t0=time.time()
while time.time()-t0<dur: rclpy.spin_once(n,timeout_sec=0.1)
def dm(v,h):
    if not v: return None
    d=int(float(v)/100); r=d+(float(v)-d*100)/60; return -r if h in 'SW' else r
print('valid sentences',len(good),'fix msgs',len(fixes))
from collections import Counter; print(Counter(s[3:6] for _,s in good))
for _,s in good:
    f=s.split(',')
    if s[3:6]=='GGA': print('GGA q=%s sats=%s hdop=%s lat=%.7f lon=%.7f alt=%s'%(f[6],f[7],f[8],dm(f[2],f[3]),dm(f[4],f[5]),f[9]))
    if s[3:6]=='RMC': print('RMC',f[1],f[2],'spd_kn',f[7])
for m in fixes[-3:]: print('FIX st',m.status.status,m.latitude,m.longitude,m.altitude,'cov',m.position_covariance[0],m.position_covariance_type)
