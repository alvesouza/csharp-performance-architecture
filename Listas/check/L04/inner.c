/* L04 Question 6: inner product with 6x1 and 6x6 unrolling (CS:APP 3e HW 5.14, 5.15).
   Build/run: gcc -O2 -o inner inner.c && ./inner */
#include <assert.h>
#include <stdio.h>

typedef double data_t;

data_t inner4(const data_t *u, const data_t *v, long n) {
    data_t sum = 0;
    for (long i = 0; i < n; i++) sum = sum + u[i] * v[i];
    return sum;
}

/* 6 x 1: six elements per iteration, one accumulator (critical path unchanged) */
data_t inner_6x1(const data_t *u, const data_t *v, long n) {
    data_t sum = 0;
    long i;
    for (i = 0; i < n - 5; i += 6)
        sum = sum + u[i] * v[i] + u[i+1] * v[i+1] + u[i+2] * v[i+2]
                  + u[i+3] * v[i+3] + u[i+4] * v[i+4] + u[i+5] * v[i+5];
    for (; i < n; i++) sum = sum + u[i] * v[i];
    return sum;
}

/* 6 x 6: six accumulators, six independent chains */
data_t inner_6x6(const data_t *u, const data_t *v, long n) {
    data_t s0 = 0, s1 = 0, s2 = 0, s3 = 0, s4 = 0, s5 = 0;
    long i;
    for (i = 0; i < n - 5; i += 6) {
        s0 = s0 + u[i]   * v[i];   s1 = s1 + u[i+1] * v[i+1];
        s2 = s2 + u[i+2] * v[i+2]; s3 = s3 + u[i+3] * v[i+3];
        s4 = s4 + u[i+4] * v[i+4]; s5 = s5 + u[i+5] * v[i+5];
    }
    for (; i < n; i++) s0 = s0 + u[i] * v[i];
    return (s0 + s1) + (s2 + s3) + (s4 + s5);
}

int main(void) {
    static data_t u[1003], v[1003];
    for (long i = 0; i < 1003; i++) { u[i] = (double)(i % 7); v[i] = (double)(i % 5) - 2.0; }
    for (long n = 0; n <= 1003; n++) {       /* every tail length; small integers: sums are exact */
        data_t a = inner4(u, v, n);
        assert(inner_6x1(u, v, n) == a);
        assert(inner_6x6(u, v, n) == a);
    }
    printf("inner4=%.1f 6x1=%.1f 6x6=%.1f (n=1003)\nL04 inner.c: all checks passed\n",
           inner4(u, v, 1003), inner_6x1(u, v, 1003), inner_6x6(u, v, 1003));
    return 0;
}
