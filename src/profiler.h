#ifndef PROFILER_H
#define PROFILER_H
#ifdef __cplusplus
extern "C" {
#endif
void profiler_start(void);
void profiler_enter(const char *name);
void profiler_exit(const char *name);
void profiler_finish(void);
#ifdef __cplusplus
}
#endif
#ifdef PROFILE
#define PROFILE_START() profiler_start()
#define ENTER() profiler_enter(__func__)
#define EXIT() profiler_exit(__func__)
#define PROFILE_FINISH() profiler_finish()
#else
#define PROFILE_START() ((void)0)
#define ENTER() ((void)0)
#define EXIT() ((void)0)
#define PROFILE_FINISH() ((void)0)
#endif
#endif
