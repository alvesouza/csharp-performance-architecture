/* L05 Question 8: Bakhvalov 2e, Ch. 10, Question 1 (Listing 10.1, mapToBucket).
   The guard `v < 50` of the lookup version is replaced by a clamp into a 51-entry table whose last
   entry is -1, so there is no conditional branch left (gcc emits cmov for the min).
   Build/run: gcc -O2 -o bucket bucket.c && ./bucket ; inspect: gcc -O2 -S bucket.c (look for cmov) */
#include <assert.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>

/* Original (left side of Listing 10.1). */
static int8_t mapToBucket_branches(unsigned v) {
    if (v < 10) return 0;
    else if (v < 20) return 1;
    else if (v < 30) return 2;
    else if (v < 40) return 3;
    else if (v < 50) return 4;
    return -1;
}

/* Book's lookup version (right side of Listing 10.1). */
static const int8_t buckets[50] = {
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
    1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
    2, 2, 2, 2, 2, 2, 2, 2, 2, 2,
    3, 3, 3, 3, 3, 3, 3, 3, 3, 3,
    4, 4, 4, 4, 4, 4, 4, 4, 4, 4 };
static int8_t mapToBucket_lookup(unsigned v) {
    if (v < (sizeof(buckets) / sizeof(int8_t)))
        return buckets[v];
    return -1;
}

/* Branch-free version: one extra entry holds the out-of-range answer. */
static const int8_t buckets51[51] = {
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
    1, 1, 1, 1, 1, 1, 1, 1, 1, 1,
    2, 2, 2, 2, 2, 2, 2, 2, 2, 2,
    3, 3, 3, 3, 3, 3, 3, 3, 3, 3,
    4, 4, 4, 4, 4, 4, 4, 4, 4, 4, -1 };
__attribute__((noinline)) int8_t mapToBucket_clamp(unsigned v) {
    unsigned i = v < 50 ? v : 50;          /* min(v, 50): compiled to cmp + cmov */
    return buckets51[i];
}

int main(void) {
    unsigned extra[] = { 50u, 51u, 99u, 1000u, 1u << 31, UINT_MAX - 1, UINT_MAX };
    for (unsigned v = 0; v < 100000; v++) {
        assert(mapToBucket_lookup(v) == mapToBucket_branches(v));
        assert(mapToBucket_clamp(v) == mapToBucket_branches(v));
    }
    for (unsigned k = 0; k < sizeof extra / sizeof extra[0]; k++)
        assert(mapToBucket_clamp(extra[k]) == -1 && mapToBucket_branches(extra[k]) == -1);
    printf("L05 bucket.c: all checks passed\n");
    return 0;
}
