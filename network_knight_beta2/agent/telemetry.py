"""Read-only host/network observations. No packet capture, scanning or DNS lookups."""
import os
import platform
import socket
from datetime import datetime,timezone
import psutil

VERSION='5.0.0-alpha'

def identity():
    stats=psutil.net_if_stats();interfaces=[]
    for name,addresses in list(psutil.net_if_addrs().items())[:32]:
        ips=[a.address for a in addresses if a.family in (socket.AF_INET,socket.AF_INET6)][:16]
        mac=next((a.address for a in addresses if a.family==psutil.AF_LINK),'')
        interfaces.append(dict(name=name[:120],ips=ips,mac=mac[:64],up=bool(stats.get(name) and stats[name].isup)))
    return dict(hostname=platform.node()[:160],os_release=(platform.system()+' '+platform.release())[:160],agent_version=VERSION,interfaces=interfaces)


def network_snapshot():
    observed=datetime.now(timezone.utc).isoformat(timespec='milliseconds')
    try:
        sockets=psutil.net_connections(kind='inet')
        records=[];names={};denied=0
        for c in sorted(sockets,key=lambda c:(0 if c.status=='ESTABLISHED' else 1 if c.status=='LISTEN' else 2,str(c.type),str(c.laddr),str(c.raddr),c.pid or 0))[:500]:
            if c.pid and c.pid not in names:
                try:names[c.pid]=psutil.Process(c.pid).name()[:160]
                except (psutil.AccessDenied,psutil.NoSuchProcess):names[c.pid]='';denied+=1
            records.append(dict(protocol='TCP' if c.type==socket.SOCK_STREAM else 'UDP',
                                local_ip=c.laddr.ip if c.laddr else '',local_port=c.laddr.port if c.laddr else 0,
                                remote_ip=c.raddr.ip if c.raddr else '',remote_port=c.raddr.port if c.raddr else 0,
                                state=c.status if c.type==socket.SOCK_STREAM else 'BOUND',pid=c.pid,process=names.get(c.pid,'')))
        counters={name[:120]:dict(bytes_sent=c.bytes_sent,bytes_received=c.bytes_recv) for name,c in list(psutil.net_io_counters(pernic=True).items())[:32]}
        limited=os.name!='nt' and hasattr(os,'geteuid') and os.geteuid()!=0
        errors=[]
        if limited:errors.append('Unprivileged Linux collection can omit sockets owned by other users.')
        if denied:errors.append(f'{denied} process names unavailable because of permissions or process exit.')
        return dict(observed=observed,status='limited' if limited or denied else 'ok',error=' '.join(errors),
                    total=len(sockets),truncated=len(sockets)>len(records),connections=records,counters=counters)
    except (psutil.Error,OSError) as exc:
        return dict(observed=observed,status='error',error=str(exc)[:1000],total=0,truncated=False,connections=[],counters={})
