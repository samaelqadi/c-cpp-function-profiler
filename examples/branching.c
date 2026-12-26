#include <stdio.h>
#include "profiler.h"

static unsigned square(unsigned n) {
    ENTER();
    unsigned result = n * n;
    EXIT();
    return result;
}

static unsigned choose(unsigned n) {
    ENTER();
    unsigned result = 0;
    if (n % 2 == 0) result = square(n);
    else result = square(n) + square(n + 1);
    EXIT();
    return result;
}

int main(void) {
    unsigned n;
    if (scanf("%u", &n) != 1 || n > 1000) return 1;
    PROFILE_START();
    ENTER();
    unsigned result = 0;
    for (unsigned i = 1; i <= n; i++) result += choose(i);
    printf("result=%u\n", result);
    EXIT();
    PROFILE_FINISH();
    return 0;
}
