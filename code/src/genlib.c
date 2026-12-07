/* U(a, b), a < b, from the definition; exact r(n) and membership for n <= L (shared library for ctypes).
 * Build: cc -O2 -shared -fPIC -o genlib.so genlib.c */
#include <stdlib.h>
int gen(long a, long b, long L, int *cnt, unsigned char *ind) {
    long *t = malloc(sizeof(long) * (L + 1)), T = 0;
    if (!t) return -1;
    for (long n = 0; n <= L; n++) { cnt[n] = 0; ind[n] = 0; }
    t[T++] = a; ind[a] = 1; t[T++] = b; ind[b] = 1;
    if (a + b <= L) cnt[a + b]++;
    for (long n = b + 1; n <= L; n++)
        if (cnt[n] == 1) {
            for (long s = 0; s < T; s++) { long m = t[s] + n; if (m > L) break; cnt[m]++; }
            t[T++] = n; ind[n] = 1;
        }
    free(t);
    return (int)T;
}
