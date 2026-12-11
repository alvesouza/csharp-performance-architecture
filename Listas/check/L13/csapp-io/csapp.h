/* Minimal stand-in for CS:APP's csapp.h, enough to run Practice Problems 10.1, 10.2 and 10.5
   verbatim with MinGW-w64 (Windows CRT: open/read/close/dup2 follow the same lowest-free-descriptor
   and open-file-table rules for these calls). Fork is not available on Windows, so 10.3 is not built. */
#include <stdio.h>
#include <stdlib.h>
#include <fcntl.h>
#include <io.h>
static inline int Open(const char *p, int f, int m) { int fd = open(p, f | O_BINARY, m); if (fd < 0) { perror(p); exit(1); } return fd; }
static inline int Read(int fd, void *b, unsigned n) { int r = read(fd, b, n); if (r < 0) { perror("read"); exit(1); } return r; }
static inline void Close(int fd) { if (close(fd) < 0) { perror("close"); exit(1); } }
static inline int Dup2(int a, int b) { int r = dup2(a, b); if (r < 0) { perror("dup2"); exit(1); } return b; }
