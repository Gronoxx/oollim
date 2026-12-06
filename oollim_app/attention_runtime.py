"""Scoped inference SDPA for the two pinned ESPnet attention implementations.

Relative-position terms and masks are retained. This changes numerical evaluation
order, not weights or context. The original path remains available for validation.
"""
import math
import types
import weakref
import torch
from torch.nn import functional as F

MODULES = ('espnet.nets.pytorch_backend.transformer.attention',
           'pxeus.espnet_import.attention')
CLASSES = ('MultiHeadedAttention', 'RelPositionMultiHeadedAttention',
           'LegacyRelPositionMultiHeadedAttention')

class AttentionRuntime:
    def __init__(self):
        self.modules = weakref.WeakKeyDictionary()
        self.calls = 0
        self.patched = 0
        self.handle = None

    def patch(self, module):
        cls = type(module)
        if cls.__module__ not in MODULES or cls.__name__ not in CLASSES or module in self.modules:
            return
        original = module.forward
        previous = module.__dict__.get('forward')
        owner = self
        relative = cls.__name__ != 'MultiHeadedAttention'
        def forward(instance, query, key, value, *args, **kwargs):
            if instance.training or torch.is_grad_enabled():
                return original(query, key, value, *args, **kwargs)
            if relative:
                pos = args[0] if args else kwargs['pos_emb']
                mask = args[1] if len(args)>1 else kwargs.get('mask')
                q, k, v = instance.forward_qkv(query, key, value)
                p = instance.linear_pos(pos).view(pos.size(0), -1, instance.h, instance.d_k).transpose(1,2)
                qu = q + instance.pos_bias_u[None,:,None,:]
                qv = q + instance.pos_bias_v[None,:,None,:]
                bias = instance.rel_shift(torch.matmul(qv, p.transpose(-2,-1))) / math.sqrt(instance.d_k)
                if mask is not None:
                    bias = bias.masked_fill(mask.unsqueeze(1).eq(0), float('-inf'))
                q = qu
            else:
                mask = args[0] if args else kwargs.get('mask')
                expand = args[1] if len(args)>1 else kwargs.get('expand_kv', False)
                q, k, v = (instance.forward_qkv(query, key, value, expand)
                           if cls.__module__.startswith("pxeus.") else instance.forward_qkv(query, key, value))
                bias = None if mask is None else mask.unsqueeze(1).ne(0)
            out = F.scaled_dot_product_attention(q, k, v, attn_mask=bias, dropout_p=0.0)
            out = out.transpose(1,2).contiguous().view(query.size(0), -1, instance.h*instance.d_k)
            instance.attn = None
            owner.calls += 1
            return instance.linear_out(out)
        self.modules[module] = previous
        module.forward = types.MethodType(forward, module)
        self.patched += 1

    def before_parent(self, module, inputs):
        # Patch children before their __call__ binds forward. No reused-id registry.
        for child in module.children():
            self.patch(child)

    def __enter__(self):
        self.handle = torch.nn.modules.module.register_module_forward_pre_hook(self.before_parent)
        return self

    def __exit__(self, *exc):
        self.handle.remove()
        for module, previous in list(self.modules.items()):
            if previous is None:
                del module.forward
            else:
                module.forward = previous
        self.modules.clear()
