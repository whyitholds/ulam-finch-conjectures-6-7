/* U(u, v) from the definition, by DIRECT recount.
 * Seeds u < v. For every n in [1, L): r(n) = #{ {x, y} : x < y, x + y = n, x, y terms }.
 * n > v is a term iff r(n) == 1; n <= v is a term iff n in {u, v}.
 * r(n) is recounted from scratch at each n by scanning the earlier terms x < n/2 and testing n - x
 * (no incremental pair-count array), so this shares no method with sweep_u_lt_v.py.
 * Output: binary file with L bytes (membership) followed by L int32 (r).
 * usage: ugen u v L outfile */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>

int main(int argc, char **argv) {
    if (argc != 5) { fprintf(stderr, "usage: ugen u v L out\n"); return 2; }
    long u = atol(argv[1]), v = atol(argv[2]), L = atol(argv[3]);
    if (!(0 < u && u < v && v < L)) { fprintf(stderr, "need 0<u<v<L\n"); return 2; }
    uint8_t *ind = calloc(L, 1);
    int32_t *r = calloc(L, sizeof(int32_t));
    long *terms = malloc(sizeof(long) * L);
    long k = 0;
    for (long n = 1; n < L; n++) {
        long c = 0;
        for (long t = 0; t < k; t++) {
            long x = terms[t];
            if (2 * x >= n) break;          /* x < y strictly */
            if (ind[n - x]) c++;
        }
        r[n] = (int32_t)c;
        int is = (n == u || n == v) ? 1 : (n > v && c == 1);
        if (is) { ind[n] = 1; terms[k++] = n; }
    }
    FILE *f = fopen(argv[4], "wb");
    if (!f) { perror("fopen"); return 1; }
    fwrite(ind, 1, L, f);
    fwrite(r, sizeof(int32_t), L, f);
    fclose(f);
    free(ind); free(r); free(terms);
    return 0;
}
