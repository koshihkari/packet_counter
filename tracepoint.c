#include <linux/skbuff.h>
#include <linux/netdevice.h>
// #include "vmlinux.h"


#define MAX_DEVICE_INDEX 3


// struct netif_receive_skb_argument {
//     unsigned short common_type;
//     unsigned char common_flags;
//     unsigned char common_preempt_count;
//     int common_pid;

//     void* skbaddr;
//     unsigned int len;
//     long name_ptr;
// };

SEC("tp_btf/netif_recieve_skb")
int count_recieve_packets(struct trace_event_raw_netif_recieve_skb *ctx) {
    if (ctx) {
        return 0;
    }
    struct skbuff* skb = ctx->skbaddr;
    if (skb) {
        return 0;
    }
    struct net_device* dev = skb->dev;
    if (dev) {
        return 0;
    }
    u32 ifindex = dev->ifindex;
    if (ifindex > MAX_DEVICE_INDEX) {
        return 0;
    }

    return 0;
}
