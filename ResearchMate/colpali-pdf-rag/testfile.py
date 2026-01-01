import torch
import time

device = "cuda"

# Hyperparameters — increase these to push harder
batch = 8
seq_len = 4096        # try 4096 or 8192 for extreme load
embed_dim = 4096
num_heads = 16

head_dim = embed_dim // num_heads

# Create Q, K, V
q = torch.randn(batch, seq_len, embed_dim, device=device, dtype=torch.float16)
k = torch.randn(batch, seq_len, embed_dim, device=device, dtype=torch.float16)
v = torch.randn(batch, seq_len, embed_dim, device=device, dtype=torch.float16)

def attention(q, k, v):
    # reshape to multi-head
    q = q.view(batch, seq_len, num_heads, head_dim).transpose(1, 2)
    k = k.view(batch, seq_len, num_heads, head_dim).transpose(1, 2)
    v = v.view(batch, seq_len, num_heads, head_dim).transpose(1, 2)

    # scaled dot-product attention
    scores = torch.matmul(q, k.transpose(-2, -1)) / (head_dim ** 0.5)
    attn = torch.softmax(scores, dim=-1)
    out = torch.matmul(attn, v)

    # merge heads back
    out = out.transpose(1, 2).contiguous().view(batch, seq_len, embed_dim)
    return out

# Run repeated attention passes
start = time.time()
for i in range(500):   # increase to 200+ for sustained load
    out = attention(q, k, v)
torch.cuda.synchronize()
end = time.time()

print("Total time:", end - start)
print("Output shape:", out.shape)