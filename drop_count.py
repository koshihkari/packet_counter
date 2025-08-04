"""
drop原因を吟味
"""

import os
import time

from bcc import BPF
from string import Template


MAX_INTERFACE_INDEX = 5
MAPNAME = "rc_packet_counter"

prog = Template("""
#ifndef STRUCT_BPF_WQ
#define STRUCT_BPF_WQ
struct bpf_wq {
        unsigned long int __opaque[2];
};
#endif                

#include <linux/skbuff.h>
#include <linux/netdevice.h>
// #include "vmlinux.h"

BPF_TABLE_PINNED("percpu_hash", u32, u64, ${MAPNAME}, ${MAX_INTERFACE_INDEX}, "/sys/fs/bpf/${MAPNAME}");                

TRACEPOINT_PROBE(skb, kfree_skb) {
    
    // パケットドロップの原因を確認
    if (arg->reason == )
    
    struct sk_buff *skb = (struct sk_buff *)args->skbaddr;
    if (!skb) { return 0; }
    struct net_device* dev = skb->dev;
    if (!dev) { return 0; }
    u32 ifindex = dev->ifindex;
    if (ifindex > ${MAX_INTERFACE_INDEX}) { return 0; }
    u64 *counter = ${MAPNAME}.lookup(&ifindex);
    if (counter) {
        *counter += 1;
    } else {
        u64 init_val = 1;
        ${MAPNAME}.update(&ifindex, &init_val);
    }
    return 0;
}
""")

text = prog.substitute(MAPNAME=MAPNAME, MAX_INTERFACE_INDEX=MAX_INTERFACE_INDEX)
b = BPF(text=text)

try:
    while True:
        table = b.get_table(MAPNAME)
        for key, value in table.items():
            print(f"key: {key.value}, value: {sum([int(elem) for elem in value])}")
        time.sleep(2)
        
except KeyboardInterrupt:
    os.remove(f"/sys/fs/bpf/{MAPNAME}")