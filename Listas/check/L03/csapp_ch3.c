/* L03 Questions 2, 3, 5: what gcc emits for the CS:APP expressions. Build: gcc -O2 -S csapp_ch3.c
   (mingw-w64 uses the Windows x64 ABI: first two integer args in rcx, rdx)
   Windows "long" is 32 bits, so the book's 64-bit long is written "long long".
   scale3.s: gcc -c scale3.s must fail (x86-64 scales are 1, 2, 4, 8 only). */
short p_elem(short *P, long long i) { return P[i * 6 - 5]; }   /* PP 3.37, P[i*6-5] */
short *p_addr(short *P, long long i) { return &P[i + 2]; }     /* PP 3.37, &P[i+2] */
long long lea_q3p(long long p, long long q) { return q + 3 * p; }          /* PP 3.6, row 3 */
void decode1(long long *xp, long long *yp, long long *zp)                   /* PP 3.5, our answer */
{ long long x = *xp, y = *yp, z = *zp; *yp = x; *zp = y; *xp = z; }
