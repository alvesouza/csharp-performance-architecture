/* L05 Question 3: CS:APP 3e Practice Problem 5.9, merge with the comparison as a data transfer.
   Build/run: gcc -O2 -o merge merge.c && ./merge ; inspect: gcc -O2 -S merge.c (look for cmov) */
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>

void merge(long src1[], long src2[], long dest[], long n) {     /* the book's version */
    long i1 = 0, i2 = 0, id = 0;
    while (i1 < n && i2 < n) {
        if (src1[i1] < src2[i2]) dest[id++] = src1[i1++];
        else dest[id++] = src2[i2++];
    }
    while (i1 < n) dest[id++] = src1[i1++];
    while (i2 < n) dest[id++] = src2[i2++];
}

void merge_cmov(long src1[], long src2[], long dest[], long n) {
    long i1 = 0, i2 = 0, id = 0;
    while (i1 < n && i2 < n) {
        long v1 = src1[i1];
        long v2 = src2[i2];
        long take1 = v1 < v2;              /* 0 or 1: no branch on the data */
        dest[id++] = take1 ? v1 : v2;      /* select of two loaded values: cmov */
        i1 += take1;
        i2 += 1 - take1;
    }
    while (i1 < n) dest[id++] = src1[i1++];
    while (i2 < n) dest[id++] = src2[i2++];
}

static int cmp(const void *a, const void *b) { long x = *(const long *)a, y = *(const long *)b; return (x > y) - (x < y); }

int main(void) {
    enum { N = 100000 };
    static long a[N], b[N], d1[2 * N], d2[2 * N];
    srand(42);
    for (int rep = 0; rep < 20; rep++) {
        long n = 1 + rand() % N;
        for (long i = 0; i < n; i++) { a[i] = rand() % 1000; b[i] = rand() % 1000; }
        qsort(a, n, sizeof(long), cmp); qsort(b, n, sizeof(long), cmp);
        merge(a, b, d1, n); merge_cmov(a, b, d2, n);
        for (long i = 0; i < 2 * n; i++) assert(d1[i] == d2[i]);
        for (long i = 1; i < 2 * n; i++) assert(d2[i - 1] <= d2[i]);
    }
    printf("L05 merge.c: all checks passed\n");
    return 0;
}
