#define _POSIX_C_SOURCE 200809L
#include "profiler.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#ifdef _WIN32
#include <windows.h>
#else
#include <time.h>
#endif

#define MAX_DEPTH 64
#define MAX_PATHS 512
#define PATH_SIZE 1024

typedef struct {
    char path[PATH_SIZE];
    unsigned long calls;
    double inclusive_us;
    double self_us;
} Path;

typedef struct {
    const char *name;
    size_t path_id;
    double start;
    double children;
} Frame;

static Path paths[MAX_PATHS];
static Frame stack[MAX_DEPTH];
static size_t path_count, depth;
static FILE *events;
static unsigned long sequence;
static double origin;

static void fail(const char *message) {
    fprintf(stderr, "Profiler: %s\n", message);
    exit(EXIT_FAILURE);
}

static double now_us(void) {
#ifdef _WIN32
    static LARGE_INTEGER frequency;
    LARGE_INTEGER count;
    if (!frequency.QuadPart && !QueryPerformanceFrequency(&frequency))
        fail("timer unavailable");
    if (!QueryPerformanceCounter(&count)) fail("timer failed");
    return (double)count.QuadPart * 1e6 / frequency.QuadPart;
#else
    struct timespec time;
    if (clock_gettime(CLOCK_MONOTONIC, &time)) fail("timer failed");
    return time.tv_sec * 1e6 + time.tv_nsec / 1000.0;
#endif
}

void profiler_start(void) {
    if (events) fail("already started");
    events = fopen("event_log.txt", "w");
    if (!events) fail("cannot open event_log.txt");
    depth = path_count = sequence = 0;
    origin = now_us();
    fprintf(events, "seq\ttime_us\tevent\tdepth\tcaller\tcallee\n");
}

void profiler_enter(const char *name) {
    if (!events || depth == MAX_DEPTH) fail("invalid entry or stack full");
    char path[PATH_SIZE];
    const char *caller = depth ? stack[depth - 1].name : "ROOT";
    int length = depth
        ? snprintf(path, sizeof path, "%s -> %s", paths[stack[depth - 1].path_id].path, name)
        : snprintf(path, sizeof path, "%s", name);
    if (length < 0 || length >= PATH_SIZE) fail("path too long");
    size_t index = 0;
    while (index < path_count && strcmp(paths[index].path, path)) index++;
    if (index == path_count) {
        if (path_count == MAX_PATHS) fail("too many paths");
        paths[index] = (Path){0};
        strcpy(paths[index].path, path);
        path_count++;
    }
    paths[index].calls++;
    fprintf(events, "%lu\t%.3f\tENTER\t%zu\t%s\t%s\n",
            ++sequence, now_us() - origin, depth, caller, name);
    stack[depth++] = (Frame){name, index, now_us(), 0};
}

void profiler_exit(const char *name) {
    double end = now_us();
    if (!depth || strcmp(stack[depth - 1].name, name)) fail("unmatched EXIT");
    Frame frame = stack[--depth];
    double elapsed = end - frame.start;
    paths[frame.path_id].inclusive_us += elapsed;
    paths[frame.path_id].self_us += elapsed - frame.children;
    if (depth) stack[depth - 1].children += elapsed;
    fprintf(events, "%lu\t%.3f\tEXIT\t%zu\t%s\t%s\n",
            ++sequence, end - origin, depth,
            depth ? stack[depth - 1].name : "ROOT", name);
}

void profiler_finish(void) {
    if (!events || depth) fail("unfinished function calls");
    if (fclose(events)) fail("cannot write event log");
    events = NULL;
    FILE *out = fopen("path_profile.txt", "w");
    if (!out) fail("cannot open path_profile.txt");
    fprintf(out, "path\tcalls\tinclusive_us\tself_us\tmean_us\n");
    for (size_t i = 0; i < path_count; i++) {
        Path *p = &paths[i];
        fprintf(out, "%s\t%lu\t%.3f\t%.3f\t%.3f\n",
                p->path, p->calls, p->inclusive_us, p->self_us,
                p->inclusive_us / p->calls);
    }
    if (fclose(out)) fail("cannot write path profile");
}
