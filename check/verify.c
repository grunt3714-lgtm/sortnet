/* verify.c — exact correctness check for one sorting network (0/1 principle).
 *
 * Usage:  verify <n> <network-file>
 *
 * A network file holds one comparator per line, "i j": wire i is compared with
 * wire j, 0 <= i < j < n, and after the compare the smaller value ends up on
 * the lower wire.  Blank lines are ignored.
 *
 * By the 0/1 principle (Knuth, TAOCP vol. 3), a network sorts every input of
 * length n if and only if it sorts every 2^n zero-one input.  This program
 * tests ALL of them — exact, never sampled.  It exits
 *   0  the network sorts every zero-one input of length n,
 *   1  the network does NOT sort (a failing input is printed), or
 *   2  the file is malformed, n is out of range, or a usage error.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXC 1000000

int main(int argc, char **argv)
{
    if (argc != 3) {
        fprintf(stderr, "usage: verify <n> <network-file>\n");
        return 2;
    }
    long n = strtol(argv[1], NULL, 10);
    if (n < 1 || n > 24) {
        fprintf(stderr, "n out of range 1..24: %ld\n", n);
        return 2;
    }
    FILE *f = fopen(argv[2], "r");
    if (!f) {
        perror(argv[2]);
        return 2;
    }

    static int ci[MAXC], cj[MAXC];
    int m = 0;
    char line[512];
    int lineno = 0;
    while (fgets(line, sizeof line, f)) {
        lineno++;
        char *p = line;
        while (*p == ' ' || *p == '\t')
            p++;
        if (*p == '\n' || *p == '\r' || *p == '\0')
            continue; /* blank line */
        char *end;
        long a = strtol(p, &end, 10);
        if (end == p) {
            fprintf(stderr, "line %d: expected an integer: %s", lineno, line);
            return 2;
        }
        while (*end == ' ' || *end == '\t')
            end++;
        char *e2;
        long b = strtol(end, &e2, 10);
        if (e2 == end) {
            fprintf(stderr, "line %d: expected a second integer: %s", lineno, line);
            return 2;
        }
        while (*e2 == ' ' || *e2 == '\t')
            e2++;
        if (*e2 != '\n' && *e2 != '\r' && *e2 != '\0') {
            fprintf(stderr, "line %d: trailing junk: %s", lineno, line);
            return 2;
        }
        if (a < 0 || b < 0 || a >= n || b >= n || a >= b) {
            fprintf(stderr, "line %d: comparator (%ld, %ld) invalid for n=%ld (need 0 <= i < j < n)\n",
                    lineno, a, b, n);
            return 2;
        }
        if (m >= MAXC) {
            fprintf(stderr, "too many comparators\n");
            return 2;
        }
        ci[m] = (int)a;
        cj[m] = (int)b;
        m++;
    }
    fclose(f);

    unsigned mask = (1u << (unsigned)n) - 1u;
    unsigned total = 1u << (unsigned)n;
    static unsigned mi[MAXC], mj[MAXC], xormask[MAXC];
    for (int k = 0; k < m; k++) {
        mi[k] = 1u << ci[k];
        mj[k] = 1u << cj[k];
        xormask[k] = mi[k] | mj[k];
    }

    for (unsigned x = 0; x < total; x++) {
        unsigned y = x;
        for (int k = 0; k < m; k++) {
            /* bit on wire i is 1 and bit on wire j (i<j) is 0 -> swap them */
            unsigned bi = y & mi[k];
            unsigned bj = y & mj[k];
            if (bi && !bj)
                y ^= xormask[k];
        }
        unsigned z = y ^ mask; /* sorted ascending (0s then 1s) flipped: prefix of ones */
        if (z & (z + 1u)) {    /* not a prefix of ones -> output not sorted */
            fprintf(stderr, "does not sort: input ");
            for (int i = 0; i < (int)n; i++)
                fputc((x >> i) & 1u ? '1' : '0', stderr);
            fprintf(stderr, " (wire 0 is leftmost), output ");
            for (int i = 0; i < (int)n; i++)
                fputc((y >> i) & 1u ? '1' : '0', stderr);
            fputc('\n', stderr);
            return 1;
        }
    }
    return 0;
}