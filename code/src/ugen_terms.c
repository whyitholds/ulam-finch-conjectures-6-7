/* U(u,v) from the definition (n is a term iff it is the sum of two distinct
   smaller terms in exactly one way), all terms <= N.  Pair counts capped at 2, added when the
   larger summand is accepted.  Usage: ugen u v N  -> terms on stdout, one per line. */
#include <stdio.h>
#include <stdlib.h>
int main(int argc, char **argv) {
    if (argc != 4) { fprintf(stderr, "usage: ugen u v N\n"); return 2; }
    long u = atol(argv[1]), v = atol(argv[2]), N = atol(argv[3]);
    unsigned char *cnt = calloc(N + 1, 1);
    long *t = malloc(sizeof(long) * (N + 1));
    long T = 0;
    t[T++] = u; t[T++] = v;
    if (u + v <= N) cnt[u + v] = 1;
    for (long n = v + 1; n <= N; n++) {
        if (cnt[n] != 1) continue;
        for (long k = 0; k < T; k++) {
            long s = t[k] + n;
            if (s > N) break;            /* t[] is increasing */
            if (cnt[s] < 2) cnt[s]++;
        }
        t[T++] = n;
    }
    for (long k = 0; k < T; k++) printf("%ld\n", t[k]);
    return 0;
}
