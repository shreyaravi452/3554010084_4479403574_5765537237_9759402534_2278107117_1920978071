import sys
import time
from resource import getrusage, RUSAGE_SELF

DELTA = 30
ALPHA = {
    'A': {'A': 0,   'C': 110, 'G': 48,  'T': 94},
    'C': {'A': 110, 'C': 0,   'G': 118, 'T': 48},
    'G': {'A': 48,  'C': 118, 'G': 0,   'T': 110},
    'T': {'A': 94,  'C': 48,  'G': 110, 'T': 0},
}

# Below this problem size (m + n) the divide-and-conquer stops and the basic DP is used. 
THRESHOLD = 256


# input / string generation
def parse_input(path):
    with open(path) as f:
        lines = [ln.strip() for ln in f if ln.strip()]
    groups = []
    for ln in lines:
        if ln.isdigit():
            groups[-1][1].append(int(ln))
        else:
            groups.append((ln, []))
    return groups[0], groups[1]


def generate(base, indices):
    s = base
    for n in indices:
        s = s[:n + 1] + s + s[n + 1:]
    return s


# basic DP
def basic_align(X, Y):
    m, n = len(X), len(Y)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        dp[i][0] = i * DELTA
    for j in range(1, n + 1):
        dp[0][j] = j * DELTA
    for i in range(1, m + 1):
        ar = ALPHA[X[i - 1]]
        prev, cur = dp[i - 1], dp[i]
        for j in range(1, n + 1):
            a = prev[j - 1] + ar[Y[j - 1]]
            b = prev[j] + DELTA
            c = cur[j - 1] + DELTA
            cur[j] = min(a, b, c)
    i, j = m, n
    r1, r2 = [], []
    while i > 0 or j > 0:
        if i > 0 and j > 0 and dp[i][j] == dp[i - 1][j - 1] + ALPHA[X[i - 1]][Y[j - 1]]:
            r1.append(X[i - 1]); r2.append(Y[j - 1]); i -= 1; j -= 1
        elif i > 0 and dp[i][j] == dp[i - 1][j] + DELTA:
            r1.append(X[i - 1]); r2.append('_'); i -= 1
        else:
            r1.append('_'); r2.append(Y[j - 1]); j -= 1
    return dp[m][n], ''.join(reversed(r1)), ''.join(reversed(r2))


# space-efficient cost: keeps only two rows
def last_row(X, Y):
    """Return f where f[j] = min cost of aligning all of X with Y[:j]."""
    n = len(Y)
    prev = [j * DELTA for j in range(n + 1)]
    for i, xc in enumerate(X, 1):
        ar = ALPHA[xc]
        cur = [i * DELTA] + [0] * n
        for j in range(1, n + 1):
            a = prev[j - 1] + ar[Y[j - 1]]
            b = prev[j] + DELTA
            c = cur[j - 1] + DELTA
            cur[j] = min(a, b, c)
        prev = cur
    return prev


# divide and conquer
def efficient_align(X, Y):
    return align_range(X, Y, 0, len(X), 0, len(Y))


def align_range(X, Y, x_start, x_end, y_start, y_end):
    """Recurse on half-open ranges so parent calls retain only the original strings."""
    m, n = x_end - x_start, y_end - y_start
    if m == 0:
        return n * DELTA, '_' * n, Y[y_start:y_end]
    if n == 0:
        return m * DELTA, X[x_start:x_end], '_' * m
    if m <= 1 or n <= 1 or m + n <= THRESHOLD:
        return basic_align(X[x_start:x_end], Y[y_start:y_end])

    mid = x_start + m // 2
    left = last_row(X[x_start:mid], Y[y_start:y_end])
    right = last_row(X[mid:x_end][::-1], Y[y_start:y_end][::-1])
    split = y_start + min(range(n + 1), key=lambda j: left[j] + right[n - j])
    # A child can inherit the entire Y range. Release both rows before descending.
    del left, right

    c1, a1, b1 = align_range(X, Y, x_start, mid, y_start, split)
    c2, a2, b2 = align_range(X, Y, mid, x_end, split, y_end)
    return c1 + c2, a1 + a2, b1 + b2


# measurement
def peak_memory_kb():
    r = getrusage(RUSAGE_SELF).ru_maxrss
    if sys.platform == 'darwin':    
        r /= 1024
    return float(r)


def main():
    in_path, out_path = sys.argv[1], sys.argv[2]
    (s0, si), (t0, ti) = parse_input(in_path)
    X, Y = generate(s0, si), generate(t0, ti)

    start = time.time()
    cost, a1, a2 = efficient_align(X, Y)
    elapsed_ms = (time.time() - start) * 1000
    mem_kb = peak_memory_kb()

    with open(out_path, 'w') as f:
        f.write(f"{cost}\n{a1}\n{a2}\n{elapsed_ms}\n{mem_kb}\n")


if __name__ == '__main__':
    main()
