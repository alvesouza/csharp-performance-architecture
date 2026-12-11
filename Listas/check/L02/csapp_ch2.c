/* L02 Questions 3, 4, 6: div16 (CS:APP PP 2.42) and counterexamples for PP 2.44 and PP 2.54.
   Build: gcc -O0 -fwrapv -o csapp_ch2 csapp_ch2.c   (-fwrapv: two's-complement wrap, as the book assumes) */
#include <stdio.h>
#include <limits.h>
#include <assert.h>

int div16(int x) { int bias = (x >> 31) & 0xF; return (x + bias) >> 4; }

int main(void) {
    /* PP 2.42: compare with C division (rounds toward zero) on a sweep and on the extremes */
    for (long long v = -100000; v <= 100000; v++) assert(div16((int)v) == (int)v / 16);
    int ext[] = {INT_MIN, INT_MIN + 1, -17, -16, -15, -1, 0, 1, 15, 16, 17, INT_MAX};
    for (unsigned i = 0; i < sizeof ext / sizeof ext[0]; i++) assert(div16(ext[i]) == ext[i] / 16);
    printf("div16 ok; div16(-17)=%d div16(-1)=%d div16(INT_MIN)=%d\n", div16(-17), div16(-1), div16(INT_MIN));

    /* PP 2.44 */
    volatile int x, y; unsigned ux, uy;
    x = INT_MIN; printf("2.44A x=INT_MIN: %d\n", (x > 0) || (x - 1 < 0));
    x = 65535;   printf("2.44C x=65535: x*x=%d -> %d\n", x * x, (x * x) >= 0);
    x = INT_MIN; printf("2.44E x=INT_MIN: %d\n", x > 0 || -x >= 0);
    int okB = 1, okD = 1, okF = 1, okG = 1;
    int samples[] = {INT_MIN, INT_MIN + 1, -8, -7, -1, 0, 1, 7, 8, 15, 65535, 123456789, INT_MAX};
    int ns = sizeof samples / sizeof samples[0];
    for (int i = 0; i < ns; i++) for (int j = 0; j < ns; j++) {
        x = samples[i]; y = samples[j]; ux = x; uy = y;
        okB &= ((x & 7) != 7 || (x << 29 < 0));
        okD &= (x < 0 || -x <= 0);
        okF &= (x + y == uy + ux);
        okG &= (x * ~y + uy * ux == -x);
    }
    printf("2.44 B D F G hold on samples: %d %d %d %d\n", okB, okD, okF, okG);

    /* PP 2.54 */
    volatile int xi = INT_MAX; volatile float f; volatile double d;
    printf("2.54A x=INT_MAX: %d\n", xi == (int)(double)xi);
    printf("2.54B x=INT_MAX: %d  ((int)(float)x=%d)\n", xi == (int)(float)xi, (int)(float)xi);
    d = 1e40;  printf("2.54C d=1e40: %d  ((float)d=%f)\n", d == (double)(float)d, (float)d);
    d = 0.1;   printf("2.54C d=0.1: %d\n", d == (double)(float)d);
    f = 0.1f;  printf("2.54D f=0.1f: %d\n", f == (float)(double)f);
    printf("2.54F: %d\n", 1.0 / 2 == 1 / 2.0);
    f = 1e20f; d = 1.0; printf("2.54H f=1e20,d=1: (f+d)-f = %g -> %d\n", (f + d) - f, (f + d) - f == d);
    return 0;
}
