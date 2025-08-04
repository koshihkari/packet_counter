# XDPでパケットカウント

import time
from string import Template
from bcc import BPF


IFNAME = "lo"
MAPNAME = IFNAME + "_count"

prog = Template("""
// BPF_PERCPU_ARRAY(${MAPNAME}, u64, 1);
BPF_TABLE_PINNED("percpu_array", u32, u64, ${MAPNAME}, 1, "/sys/fs/bpf/${MAPNAME}");

int count_recieve_packets(struct xdp_md *ctx) {
    u32 key = 0;
    u64 *count = ${MAPNAME}.lookup(&key);
    if (count) {
        *count += 1;
    }
    return XDP_PASS;
}
""")

text = prog.substitute(MAPNAME=MAPNAME)
# print(text)
b = BPF(text=text)
fn = b.load_func("count_recieve_packets", BPF.XDP)
b.attach_xdp(IFNAME, fn, 0)
t = 0
try:
    while True:
        packet_counter = b.get_table(MAPNAME).sum(0).value
        print(f"packets: {packet_counter}, time: {t}s, device: {IFNAME}")
        time.sleep(2)
        t += 2
except KeyboardInterrupt:
    b.remove_xdp(IFNAME)
    