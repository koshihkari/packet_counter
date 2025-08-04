from bcc import BPF
text = """
BPF_TABLE("array", u32, u64, test, 1024);

"""
b = BPF(text=text)
