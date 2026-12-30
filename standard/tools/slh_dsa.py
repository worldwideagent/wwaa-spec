"""SLH-DSA with SHAKE (FIPS 205), pure mode, for checking the published test vectors.

Standard library only. It is written to be read and to check vectors. It is not constant time
and it must not hold a real key.
"""

import hashlib

PARAMS = {
    # name: n, h, d, h', a, k, m
    "slh-dsa-shake-128s": (16, 63, 7, 9, 12, 14, 30),
    "slh-dsa-shake-128f": (16, 66, 22, 3, 6, 33, 34),
    "slh-dsa-shake-256s": (32, 64, 8, 8, 14, 22, 47),
}
WOTS_HASH, WOTS_PK, TREE, FORS_TREE, FORS_ROOTS, WOTS_PRF, FORS_PRF = range(7)


def _shake(data, size):
    return hashlib.shake_256(data).digest(size)


def _address(layer, tree, kind, a=0, b=0, c=0):
    return (layer.to_bytes(4, "big") + tree.to_bytes(12, "big") + kind.to_bytes(4, "big")
            + a.to_bytes(4, "big") + b.to_bytes(4, "big") + c.to_bytes(4, "big"))


def _digits(data, bits, count):
    value, held, position, out = 0, 0, 0, []
    for _ in range(count):
        while held < bits:
            value = (value << 8) | data[position]
            position += 1
            held += 8
        held -= bits
        out.append((value >> held) & ((1 << bits) - 1))
        value &= (1 << held) - 1
    return out


class SLHDSA:
    def __init__(self, suite):
        self.n, self.h, self.d, self.hp, self.a, self.k, self.m = PARAMS[suite]
        self.len = 2 * self.n + 3
        self.public_size = 2 * self.n
        self.signature_size = self.n * (1 + self.k * (1 + self.a) + self.h + self.d * self.len)

    # one-time signatures
    def _checksummed(self, message):
        digits = _digits(message, 4, 2 * self.n)
        total = sum(15 - x for x in digits)
        return digits + _digits((total << 4).to_bytes(2, "big"), 4, 3)

    def _chain(self, seed, value, start, steps, layer, tree, pair, index):
        for step in range(start, start + steps):
            value = _shake(seed + _address(layer, tree, WOTS_HASH, pair, index, step) + value, self.n)
        return value

    def _wots_secret(self, seed, secret, layer, tree, pair, index):
        return _shake(seed + _address(layer, tree, WOTS_PRF, pair, index) + secret, self.n)

    def _wots_public(self, seed, secret, layer, tree, pair):
        ends = [self._chain(seed, self._wots_secret(seed, secret, layer, tree, pair, i), 0, 15,
                            layer, tree, pair, i) for i in range(self.len)]
        return _shake(seed + _address(layer, tree, WOTS_PK, pair) + b"".join(ends), self.n)

    def _tree(self, leaves, node):
        """Return every level of a hash tree. node(height, index, left + right) hashes one node."""
        levels = [leaves]
        while len(levels[-1]) > 1:
            row = levels[-1]
            levels.append([node(len(levels), i, row[2 * i] + row[2 * i + 1]) for i in range(len(row) // 2)])
        return levels

    def _xmss(self, seed, secret, layer, tree):
        leaves = [self._wots_public(seed, secret, layer, tree, i) for i in range(1 << self.hp)]
        return self._tree(leaves, lambda z, i, both: _shake(
            seed + _address(layer, tree, TREE, 0, z, i) + both, self.n))

    # keys
    def keypair(self, secret_seed, secret_prf, public_seed):
        root = self._xmss(public_seed, secret_seed, self.d - 1, 0)[-1][0]
        return public_seed + root, (secret_seed, secret_prf, public_seed, root)

    def _split(self, digest):
        size = (self.k * self.a + 7) // 8
        tree_bits = self.h - self.hp
        tree_size, leaf_size = (tree_bits + 7) // 8, (self.hp + 7) // 8
        tree = int.from_bytes(digest[size:size + tree_size], "big") % (1 << tree_bits)
        leaf = int.from_bytes(digest[size + tree_size:size + tree_size + leaf_size], "big") % (1 << self.hp)
        return _digits(digest[:size], self.a, self.k), tree, leaf

    def sign(self, message, secret_key, context=b""):
        """Deterministic signing, so that the published vectors can be made again."""
        secret, prf, seed, root = secret_key
        message = b"\x00" + bytes([len(context)]) + context + message
        randomizer = _shake(prf + seed + message, self.n)
        indices, tree, leaf = self._split(_shake(randomizer + seed + root + message, self.m))
        out, roots = [randomizer], []
        for i, chosen in enumerate(indices):
            base = i << self.a
            secrets = [_shake(seed + _address(0, tree, FORS_PRF, leaf, 0, base + j) + secret, self.n)
                       for j in range(1 << self.a)]
            leaves = [_shake(seed + _address(0, tree, FORS_TREE, leaf, 0, base + j) + value, self.n)
                      for j, value in enumerate(secrets)]
            levels = self._tree(leaves, lambda z, x, both, i=i: _shake(
                seed + _address(0, tree, FORS_TREE, leaf, z, (i << (self.a - z)) + x) + both, self.n))
            out.append(secrets[chosen])
            out += [levels[z][(chosen >> z) ^ 1] for z in range(self.a)]
            roots.append(levels[-1][0])
        value = _shake(seed + _address(0, tree, FORS_ROOTS, leaf) + b"".join(roots), self.n)
        for layer in range(self.d):
            out += [self._chain(seed, self._wots_secret(seed, secret, layer, tree, leaf, i), 0, digit,
                                layer, tree, leaf, i) for i, digit in enumerate(self._checksummed(value))]
            levels = self._xmss(seed, secret, layer, tree)
            out += [levels[z][(leaf >> z) ^ 1] for z in range(self.hp)]
            value, leaf, tree = levels[-1][0], tree % (1 << self.hp), tree >> self.hp
        return b"".join(out)

    def verify(self, message, signature, public_key, context=b""):
        n = self.n
        if len(public_key) != self.public_size or len(signature) != self.signature_size:
            return False
        parts = [signature[i:i + n] for i in range(0, len(signature), n)]
        take = iter(parts).__next__
        seed, root = public_key[:n], public_key[n:]
        message = b"\x00" + bytes([len(context)]) + context + message
        indices, tree, leaf = self._split(_shake(take() + seed + root + message, self.m))
        roots = []
        for i, chosen in enumerate(indices):
            index = (i << self.a) + chosen
            node = _shake(seed + _address(0, tree, FORS_TREE, leaf, 0, index) + take(), n)
            for z in range(self.a):
                other = take()
                both = other + node if (index >> z) & 1 else node + other
                node = _shake(seed + _address(0, tree, FORS_TREE, leaf, z + 1, index >> (z + 1)) + both, n)
            roots.append(node)
        node = _shake(seed + _address(0, tree, FORS_ROOTS, leaf) + b"".join(roots), n)
        for layer in range(self.d):
            ends = [self._chain(seed, take(), digit, 15 - digit, layer, tree, leaf, i)
                    for i, digit in enumerate(self._checksummed(node))]
            node = _shake(seed + _address(layer, tree, WOTS_PK, leaf) + b"".join(ends), n)
            for z in range(self.hp):
                other = take()
                both = other + node if (leaf >> z) & 1 else node + other
                node = _shake(seed + _address(layer, tree, TREE, 0, z + 1, leaf >> (z + 1)) + both, n)
            leaf, tree = tree % (1 << self.hp), tree >> self.hp
        return node == root
