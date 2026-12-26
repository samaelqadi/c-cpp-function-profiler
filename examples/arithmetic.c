#include <stdio.h>
#include <stdint.h>
#include "profiler.h"

static uint64_t work(unsigned n) {
    ENTER();
    uint64_t sum = 0;
    for (unsigned i = 0; i < n; i++) sum += (i * 17u) % 101u;
    EXIT();
    return sum;
}

static uint64_t first(unsigned n) {
    ENTER();
    uint64_t value = work(n) + work(n / 2);
    EXIT();
    return value;
}

static uint64_t second(unsigned n) {
    ENTER();
    uint64_t value = work(n / 3);
    EXIT();
    return value;
}

int main(void) {
    unsigned n, repeats;
    if (scanf("%u%u", &n, &repeats) != 2 || !n || !repeats) return 1;
    PROFILE_START();
    ENTER();
    uint64_t result = 0;
    for (unsigned i = 0; i < repeats; i++) {
        result += first(n);
        result += second(n);
    }
    printf("result=%llu\n", (unsigned long long)result);
    EXIT();
    PROFILE_FINISH();
    return 0;
}
